"""Read a local movie and make a review folder. Python 3.9+ & FFmpeg."""
import argparse
import html
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
    if p.returncode:
        raise ValueError(p.stderr[-900:] or "FFmpeg did not finish")
    return p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("out", type=Path, help="New output folder, must not already exist")
    parser.add_argument("--times", nargs="+", type=float, help="Seconds from start, up to 36")
    parser.add_argument("--scan", action="store_true", help="Full decode and candidate black, freeze, silence and loudness scan")
    args = parser.parse_args()
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        parser.error("Add ffmpeg and ffprobe to PATH")
    if not args.video.is_file():
        parser.error("Expected a local file")
    video = str(args.video.resolve())
    info = json.loads(run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries",
                           "format=duration:stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,sample_rate,channels,duration:stream_disposition=attached_pic:stream_side_data=rotation",
                           "-of", "json", video]).stdout)
    streams = info.get("streams", [])
    v = next((s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if not v:
        parser.error("No playable video stream")
    dur = float(v.get("duration") or info.get("format", {}).get("duration", 0))
    if not math.isfinite(dur) or dur <= 0:
        parser.error("Unknown duration. Inspect timestamps or remux to a copy first.")
    times = args.times or [round(dur * x, 5) for x in (.025, .19, .39, .59, .78, .945)]
    if len(times) > 36 or any(not 0 <= t < dur for t in times):
        parser.error(f"Choose up to 36 seconds in [0, {dur})")
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    base = ["ffmpeg", "-hide_banner", "-nostdin", "-n", "-protocol_whitelist", "file"]
    aud = [s for s in streams if s["codec_type"] == "audio"]
    report = {"source": args.video.name, "duration": dur, "streams": streams, "audio_tracks": len(aud),
              "sample_requests_s": times, "scan": "not requested", "candidates": []}
    body = []
    for i, t in enumerate(times):
        name = f"still-{i+1:02d}.jpg"
        run(base + ["-v", "error", "-ss", str(t), "-i", video, "-map", f"0:{v['index']}", "-an",
                    "-vf", "scale='min(960,iw)':-2", "-frames:v", "1", "-q:v", "3", str(out / name)])
        if not (out / name).is_file():
            raise ValueError(f"No image at {t}s. Try an earlier timestamp in a new folder.")
        body.append(f'<figure><img src="{name}"><figcaption>{t:.3f} s</figcaption></figure>')
    if args.scan:
        filters = ["-map", f"0:{v['index']}", "-vf",
                   "blackdetect=d=0.10:pix_th=0.10,freezedetect=n=-50dB:d=0.7"]
        if aud:
            filters += ["-map", "0:a:0", "-af", "silencedetect=n=-50dB:d=0.5,ebur128=peak=true:framelog=verbose"]
        p = run(base + ["-nostats", "-xerror", "-i", video] + filters + ["-f", "null", "-"])
        lines = [line.split("] ")[-1].strip() for line in p.stderr.splitlines()
                 if re.search(r"black_start:|freeze_(start|duration|end):|silence_(start|end):", line)]
        report.update(scan="decoded selected video and first audio if present", candidates=lines)
        if aud:
            summary = p.stderr.rsplit("Summary:", 1)[-1]
            for key, regex in [("integrated_lufs", r"I:\s+([-.\d]+) LUFS"), ("true_peak_dbfs", r"Peak:\s+([-.\d]+) dBFS")]:
                match = re.search(regex, summary)
                if match:
                    report[key] = float(match.group(1))
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    (out / "report.json").write_text(payload, encoding="utf8")
    page = """<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>沐光 · 审片记录</title><style>body{background:#101319;color:#f4ede4;margin:4%;font:16px/1.6 system-ui}
main{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(370px,100%),1fr))}
figure{margin:0}img{width:100%}figcaption{color:#fca760}pre{overflow:auto;background:#191e25;padding:20px}</style>
<h1>沐光 / 抽帧记录</h1><p>时间为请求取样点。黑场、静帧与静音是复看线索，不能直接判错。</p><main>"""
    (out / "index.html").write_text(page + "".join(body) + "</main><pre>" + html.escape(payload) + "</pre></html>", encoding="utf8")
    print(out / "index.html")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
