"""Assemble local SDR source ranges into an H.264 review copy with an editable CSV."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
    if r.returncode:
        raise ValueError(r.stderr[-900:] or "Transcode failed")
    return r.stdout


def probe(p):
    return json.loads(run(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                           "-show_streams", "-show_format", "-of", "json", str(p)]))


def video(meta):
    return next((s for s in meta["streams"] if s["codec_type"] == "video"
                 and not s.get("disposition", {}).get("attached_pic")), None)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--fps", choices=[24, 25, 30, 50, 60], type=int, default=25)
    ap.add_argument("--portrait", action="store_true")
    args = ap.parse_args()
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        ap.error("Install FFmpeg with ffprobe first")
    rows = list(csv.DictReader(args.plan.read_text(encoding="utf-8-sig").splitlines()))
    if not 1 <= len(rows) <= 48:
        ap.error("Provide a short sequence of 1 to 48 rows")
    fps = args.fps
    w, h = (720, 1280) if args.portrait else (1280, 720)
    clips = []
    total = 0
    # Media must be local to the plan folder. Disallow URL and path traversal.
    root = args.plan.resolve().parent
    for row in rows:
        p = (root / row["source"]).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            ap.error("Use media in the plan folder or its subdirectories")
        meta = probe(p)
        v = video(meta)
        if not v or v.get("color_transfer") in ("smpte2084", "arib-std-b67"):
            ap.error("Use an SDR movie or a correctly converted SDR proxy")
        a = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)
        t0, t1 = float(row["in_s"]), float(row["out_s"])
        dur = float(v.get("duration") or meta["format"].get("duration", 0))
        if not 0 <= t0 < t1 <= dur + 0.001:
            ap.error(f"Bad source range for {p.name}, duration {dur:g}s")
        if a and abs(float(a.get("start_time",0))-float(v.get("start_time",0))) > 0.01:
            ap.error("Non-aligned source streams. Make a synchronized proxy first.")
        count = round((t1-t0)*fps)
        if count < 1:
            ap.error("A cut is shorter than one output frame")
        clips.append((p, v["index"], a["index"] if a else None, t0, count))
        total += count
    if total > fps * 600:
        ap.error("Split rough cuts longer than ten minutes into sequences")
    d = args.out.resolve()
    d.mkdir(parents=True, exist_ok=False)
    ins, filters, pairs, timeline = [], [], [], []
    start = 0
    for i, (p, vi, ai, t0, count) in enumerate(clips):
        dur = count / fps
        ins.extend(["-protocol_whitelist", "file", "-ss", str(t0), "-t", str(dur+0.25), "-i", str(p)])
        filters.append(f"[{i}:{vi}]setpts=PTS-STARTPTS,fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=0.1,"
                       f"trim=end_frame={count},setpts=PTS-STARTPTS[v{i}]")
        src = f"[{i}:{ai}]asetpts=PTS-STARTPTS,aresample=48000,apad" if ai is not None else "anullsrc=r=48000:cl=stereo"
        filters.append(f"{src},aformat=sample_rates=48000:channel_layouts=stereo,atrim=duration={dur},asetpts=PTS-STARTPTS[a{i}]")
        pairs.append(f"[v{i}][a{i}]")
        timeline.append([i+1, p.relative_to(root).as_posix(), t0, start, start+count, fps, ai is not None])
        start += count
    filters.append("".join(pairs)+f"concat=n={len(clips)}:v=1:a=1[v][a]")
    target = d / "roughcut.mp4"
    run(["ffmpeg","-hide_banner","-v","error","-nostdin","-n",*ins,"-filter_complex",";".join(filters),
         "-map","[v]","-map","[a]","-map_metadata","-1","-c:v","libx264","-preset","veryfast","-crf","17",
         "-c:a","aac","-b:a","192k","-movflags","+faststart",str(target)])
    final = video(probe(target))
    if not final or int(final.get("nb_frames", -1)) != total:
        raise ValueError("Unexpected output length. Check timing before using this preview.")
    with (d/"timeline.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["shot","source","source_in_s","in_frame","out_frame_exclusive","fps","source_audio"])
        for line in timeline:
            line[1] = "./" + line[1]
            writer.writerow(line)
    print(f"{target.name}: {total} frames, {total/fps:g}s")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as e:
        sys.exit(str(e))
