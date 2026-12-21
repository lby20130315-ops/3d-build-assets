#!/usr/bin/env python3
"""Blender headless helper: import a 3D model, normalize it, optionally decimate /
downscale textures / join meshes, then export a GLB.

Run inside Blender (3.6+ / 4.x):

  blender -b --python templates/blender_prepare_glb.py -- \
      --input raw.glb --output out.glb \
      --max-tris 60000 --texture-size 1024 --apply-transforms --join

Notes:
  - This is a starting template: inspect the result visually before shipping.
  - glTF convention: +Y up, meters, model front faces +Z.
  - For STEP/CAD files convert to mesh in FreeCAD or use a CAD tessellation tool first.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import bpy

IMPORTERS = {
    ".glb": lambda path: bpy.ops.import_scene.gltf(filepath=path),
    ".gltf": lambda path: bpy.ops.import_scene.gltf(filepath=path),
    ".fbx": lambda path: bpy.ops.import_scene.fbx(filepath=path),
    ".obj": lambda path: bpy.ops.wm.obj_import(filepath=path),
    ".stl": lambda path: bpy.ops.wm.stl_import(filepath=path),
    ".ply": lambda path: bpy.ops.wm.ply_import(filepath=path),
}


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser(description="Prepare and export a GLB with Blender (headless).")
    p.add_argument("--input", required=True, help="input model: .glb/.gltf/.fbx/.obj/.stl/.ply")
    p.add_argument("--output", required=True, help="output .glb path")
    p.add_argument("--max-tris", type=int, default=0, help="total triangle budget; decimates when exceeded (0 = off)")
    p.add_argument("--texture-size", type=int, default=0, help="downscale textures whose max side exceeds this px (0 = off)")
    p.add_argument("--join", action="store_true", help="join all mesh objects into one object")
    p.add_argument("--apply-transforms", action="store_true", help="apply rotation & scale on mesh objects")
    p.add_argument("--json", action="store_true", help="print one-line JSON summary")
    return p.parse_args(argv)


def mesh_objects():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def total_tris():
    deps = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in mesh_objects():
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        mesh.calc_loop_triangles()
        total += len(mesh.loop_triangles)
        ev.to_mesh_clear()
    return total


def select_only(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def apply_transforms(objs):
    for obj in objs:
        select_only([obj])
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def join_meshes(objs):
    if len(objs) < 2:
        return objs[0] if objs else None
    select_only(objs)
    bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def decimate(objs, target_tris, current_tris):
    if target_tris <= 0 or current_tris <= target_tris:
        return
    ratio = max(0.01, target_tris / float(current_tris))
    for obj in objs:
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        select_only([obj])
        mod = obj.modifiers.new(name="PrepDecimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=mod.name)


def downscale_textures(max_size):
    if max_size <= 0:
        return 0
    changed = 0
    for img in list(bpy.data.images):
        try:
            w, h = img.size
        except Exception:  # noqa: BLE001
            continue
        if w <= 0 or h <= 0:
            continue
        longest = max(w, h)
        if longest <= max_size:
            continue
        scale = max_size / float(longest)
        img.scale(max(1, round(w * scale)), max(1, round(h * scale)))
        try:
            img.pack()
        except Exception:  # noqa: BLE001
            pass
        changed += 1
    return changed


def main():
    args = parse_args()
    ext = os.path.splitext(args.input)[1].lower()
    if ext not in IMPORTERS:
        raise SystemExit(f"unsupported input format: {ext} (supported: {', '.join(IMPORTERS)})")
    if not os.path.exists(args.input):
        raise SystemExit(f"input not found: {args.input}")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    IMPORTERS[ext](args.input)
    objs = mesh_objects()
    if not objs:
        raise SystemExit("no mesh objects imported")

    if args.apply_transforms:
        apply_transforms(objs)

    tris_before = total_tris()

    if args.join:
        join_meshes(mesh_objects())
        objs = mesh_objects()

    decimate(objs, args.max_tris, total_tris())
    resized = downscale_textures(args.texture_size)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    select_only(objs)
    bpy.ops.export_scene.gltf(
        filepath=args.output,
        export_format="GLB",
        use_selection=False,
        export_yup=True,
        export_apply=True,
        export_animations=True,
        export_skins=True,
        export_morph=True,
    )

    summary = {
        "input": args.input,
        "output": args.output,
        "tris_before": tris_before,
        "tris_after": total_tris(),
        "mesh_objects": len(mesh_objects()),
        "materials": len(bpy.data.materials),
        "textures_resized": resized,
        "output_mb": round(os.path.getsize(args.output) / 1048576.0, 2) if os.path.exists(args.output) else None,
    }
    if args.json:
        print("3D_BUILD_SUMMARY " + json.dumps(summary, ensure_ascii=False))
    else:
        print("[3d-build-assets] " + json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
