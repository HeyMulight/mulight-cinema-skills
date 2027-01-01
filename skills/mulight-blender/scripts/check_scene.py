"""Run inside a fresh background Blender. Never saves changes to the blend."""
import argparse
import bpy
from collections import Counter
import json
from pathlib import Path
import sys
import time


def main():
    if not bpy.app.background or "--" not in sys.argv:
        raise RuntimeError("Use Blender --background ... --python check_scene.py -- NEW_FOLDER")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--frames", nargs="+", type=int, help="One to four preview frames")
    parser.add_argument("--side", type=int, default=800, help="Approximate long side, 160..1600")
    parser.add_argument("--samples", type=int, default=8, help="Cycles preview samples, 1..64")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = bpy.context.scene
    r = scene.render
    frames = list(dict.fromkeys(args.frames or []))
    if len(frames) > 4 or any(f < scene.frame_start or f > scene.frame_end for f in frames):
        raise ValueError("Choose up to four frames within the scene range.")
    if not 160 <= args.side <= 1600 or not 1 <= args.samples <= 64:
        raise ValueError("Side or sample count out of bounds.")
    if frames and not scene.camera:
        raise ValueError("No active camera. Choose a camera first.")
    # File Output nodes may write to the original production directory.
    if frames and (getattr(r, "use_compositing", True) and
                   (getattr(scene, "compositing_node_group", None) or getattr(scene, "node_tree", None))):
        raise ValueError("Active compositor. Use report-only mode, then render in an isolated copy after checking file outputs.")
    editor = scene.sequence_editor
    strips = getattr(editor, "strips", None) or getattr(editor, "sequences", ())
    if frames and len(strips) and getattr(r, "use_sequencer", True):
        raise ValueError("Active sequencer. Verify the intended output before previewing.")
    d = args.out.resolve()
    d.mkdir(parents=True, exist_ok=False)
    missing = []
    for group in ("images", "libraries", "movieclips", "sounds", "fonts", "volumes", "cache_files"):
        for item in getattr(bpy.data, group, []):
            path = getattr(item, "filepath", "")
            if not path or path == "<builtin>" or getattr(item, "packed_file", None) or getattr(item, "packed_files", None):
                continue
            if group == "images" and item.source in {"GENERATED", "VIEWER"}:
                continue
            if not Path(bpy.path.abspath(path, library=item.library)).exists():
                missing.append({"type": group, "name": item.name})
    fps = r.fps / r.fps_base
    report = dict(blender=bpy.app.version_string, file=Path(bpy.data.filepath).name, scene=scene.name,
                  camera=scene.camera.name if scene.camera else None, engine=r.engine, fps=fps,
                  range=[scene.frame_start, scene.frame_end], frame_step=scene.frame_step,
                  duration_s=(scene.frame_end-scene.frame_start+1)/fps,
                  nominal_px=[r.resolution_x, r.resolution_y], percent=r.resolution_percentage,
                  scaled_px=[int(v*r.resolution_percentage/100) for v in (r.resolution_x,r.resolution_y)],
                  pixel_aspect=[r.pixel_aspect_x,r.pixel_aspect_y], border_render=r.use_border,
                  unit=scene.unit_settings.system, view=scene.view_settings.view_transform,
                  object_types=dict(Counter(o.type for o in scene.objects)),
                  camera_cuts=[{"frame":m.frame,"camera":m.camera.name} for m in scene.timeline_markers if m.camera],
                  check_external_paths=missing, previews=[])
    def write():
        (d / "scene.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    write()
    if not frames:
        return
    if r.use_border or r.use_multiview:
        raise ValueError("Border render or multiview enabled. Inspect scene.json and use a dedicated copy.")
    scale = min(1.0, args.side/max(r.resolution_x, r.resolution_y))
    r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = [max(4,round(x*scale)) for x in (r.resolution_x,r.resolution_y)]
    if r.engine == "CYCLES":
        scene.cycles.samples = args.samples
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.use_file_extension = True
    for frame in frames:
        scene.frame_set(frame)
        output = d / f"proof-{frame:05d}.png"
        r.filepath = str(output)
        start = time.monotonic()
        result = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in result or not output.is_file():
            raise RuntimeError(f"No preview at frame {frame}")
        report["previews"].append({"frame":frame,"camera":scene.camera.name,"image":output.name,
                                   "seconds":round(time.monotonic()-start,3),"px":[r.resolution_x,r.resolution_y]})
        write()


if __name__ == "__main__":
    main()
