#!/usr/bin/env python3
"""
Automated STL exporter, multi-angle preview renderer, and trimesh geometry
validator for the Parametric Precision Sanding Tool Kit.

Usage:
    uv run python projects/precision-sanding-kit/scripts/export_kit.py --mode prototype
    uv run python projects/precision-sanding-kit/scripts/export_kit.py --mode all
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[3]
PROJECT_DIR = Path(__file__).resolve().parents[1]
MASTER_SCAD = PROJECT_DIR / "precision_sanding_tool.scad"
PRESETS_JSON = PROJECT_DIR / "presets" / "tools.json"
BUILD_DIR = PROJECT_DIR / "build"

X2D_BED = (256.0, 256.0, 260.0)


def _openscad_env() -> dict[str, str]:
    env = os.environ.copy()
    env["OPENSCADPATH"] = str(ROOT / "lib")
    return env


def _filter_sandbox_err(stderr_text: str) -> list[str]:
    """Return real OpenSCAD WARNING/ERROR lines (ignoring sandbox Documents stat noise)."""
    bad = []
    for line in stderr_text.splitlines():
        if "Operation not permitted [\"/Users/" in line and "Documents\"]" in line:
            continue
        if re.search(r"\b(WARNING|ERROR)\b", line):
            bad.append(line.strip())
    return bad


def _parse_echo_spec(output: str) -> dict[str, str]:
    for line in output.splitlines():
        if "[SANDING_TOOL]" in line:
            # Parse key=val pairs
            pairs = re.findall(r"(\w+)=([^\s\"]+)", line)
            return dict(pairs)
    return {}


def run_openscad(
    scad_file: Path,
    out_file: Path,
    defines: dict[str, Any] | None = None,
    camera: str | None = None,
    imgsize: tuple[int, int] | None = None,
    colorscheme: str = "Tomorrow",
) -> tuple[bool, list[str], dict[str, str], str]:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["openscad", "--backend=manifold", "-o", str(out_file)]
    if imgsize is not None:
        cmd += ["--render", f"--imgsize={imgsize[0]},{imgsize[1]}", f"--colorscheme={colorscheme}"]
        if camera:
            cmd += [f"--camera={camera}", "--viewall", "--autocenter"]
        else:
            cmd += ["--viewall", "--autocenter"]
    if defines:
        for k, v in defines.items():
            if isinstance(v, bool):
                val = "true" if v else "false"
            elif isinstance(v, str):
                val = f'"{v}"'
            else:
                val = str(v)
            cmd += ["-D", f"{k}={val}"]
    cmd.append(str(scad_file))

    proc = subprocess.run(
        cmd,
        env=_openscad_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    combined = proc.stdout + "\n" + proc.stderr
    errors = _filter_sandbox_err(combined)
    spec = _parse_echo_spec(combined)
    ok = (proc.returncode == 0) and (len(errors) == 0) and out_file.exists()
    return ok, errors, spec, combined


def validate_mesh(stl_path: Path, expected_max_bed: tuple[float, float, float] = X2D_BED) -> dict[str, Any]:
    mesh = trimesh.load(str(stl_path), force="mesh")
    if not isinstance(mesh, trimesh.Trimesh):
        return {"ok": False, "error": f"Loaded object is not a Trimesh: {type(mesh)}"}

    bounds = mesh.bounds
    extents = mesh.extents
    z_min, z_max = float(bounds[0][2]), float(bounds[1][2])
    vol_mm3 = float(mesh.volume)
    area_mm2 = float(mesh.area)

    # Check overhangs: faces whose normal points downward with angle > 47 deg from vertical
    # (excluding bed-contact faces at z ~ 0, i.e., normal z < -0.98 and centroid z < 0.15 mm)
    normals = mesh.face_normals
    centroids = mesh.triangles_center
    face_areas = mesh.area_faces
    nz = normals[:, 2]
    # Overhang angle from horizontal: if nz < 0, angle from vertical is arccos(-nz);
    # Wait: overhang angle measured from vertical (standard slicer convention):
    # vertical wall => nz = 0 (0 deg overhang); 45 deg chamfer => nz = -0.707 (45 deg overhang);
    # horizontal bridge/overhang => nz = -1.0 (90 deg overhang).
    # So severe overhang (> 48 deg from vertical) means nz < -sin(48 deg) = -0.743
    # AND NOT resting on the build plate (centroid z > 0.25 mm).
    severe_mask = (nz < -math.sin(math.radians(48.0))) & (centroids[:, 2] > 0.25)
    severe_overhang_area = float(np.sum(face_areas[severe_mask]))

    # Check bed contact area (faces with z < 0.08 mm and nz < -0.95)
    bed_mask = (nz < -0.95) & (centroids[:, 2] < 0.08)
    bed_contact_area = float(np.sum(face_areas[bed_mask]))

    # Estimate filament mass (PLA ~1.24 g/cm^3, at ~55% effective fill for 4 walls + 25% gyroid)
    est_mass_g = (vol_mm3 / 1000.0) * 1.24 * 0.62

    fits_bed = bool(
        extents[0] <= expected_max_bed[0]
        and extents[1] <= expected_max_bed[1]
        and extents[2] <= expected_max_bed[2]
    )

    is_watertight = bool(mesh.is_watertight)
    is_winding = bool(mesh.is_winding_consistent)
    is_volume = bool(mesh.is_volume)

    return {
        "ok": bool(is_watertight and is_winding and fits_bed and abs(z_min) < 0.05),
        "watertight": is_watertight,
        "winding_consistent": is_winding,
        "is_volume": is_volume,
        "faces": int(len(mesh.faces)),
        "vertices": int(len(mesh.vertices)),
        "bounds_mm": {
            "x": [round(float(bounds[0][0]), 3), round(float(bounds[1][0]), 3)],
            "y": [round(float(bounds[0][1]), 3), round(float(bounds[1][1]), 3)],
            "z": [round(z_min, 3), round(z_max, 3)],
        },
        "extents_mm": [round(float(e), 3) for e in extents],
        "volume_mm3": round(vol_mm3, 1),
        "surface_area_mm2": round(area_mm2, 1),
        "bed_contact_area_mm2": round(bed_contact_area, 1),
        "severe_overhang_area_mm2": round(severe_overhang_area, 2),
        "est_pla_mass_g": round(est_mass_g, 2),
        "fits_x2d_bed": fits_bed,
    }


def make_contact_sheet(images: list[tuple[str, Path]], out_png: Path, cols: int = 3, title: str = "") -> None:
    if not images:
        return
    rows = math.ceil(len(images) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4.8, rows * 3.8), dpi=140)
    if rows == 1 and cols == 1:
        axes = np.array([[axes]])
    elif rows == 1:
        axes = np.array([axes])
    elif cols == 1:
        axes = np.array([[ax] for ax in axes])

    for idx, ax in enumerate(axes.flat):
        if idx < len(images):
            label, p = images[idx]
            if p.exists():
                img = mpimg.imread(str(p))
                ax.imshow(img)
            ax.set_title(label, fontsize=10, fontweight="bold", pad=4)
        ax.axis("off")

    if title:
        fig.suptitle(title, fontsize=13, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.96] if title else None)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_png), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def process_tool(tool: dict[str, Any], out_stl_dir: Path, out_render_dir: Path, render_detail: bool = True) -> dict[str, Any]:
    tid = tool["id"]
    defines = {
        "profile": tool["profile"],
        "profile_dim": float(tool["dim"]),
        "handle_style": tool.get("handle_style", "straight"),
        "handle_bend_dir": tool.get("handle_bend_dir", "auto"),
    }
    if "paper_thickness" in tool:
        defines["paper_thickness"] = float(tool["paper_thickness"])

    stl_path = out_stl_dir / f"{tid}.stl"
    ok, errs, spec, _ = run_openscad(MASTER_SCAD, stl_path, defines=defines)
    result: dict[str, Any] = {
        "id": tid,
        "name": tool["name"],
        "profile": tool["profile"],
        "dim": tool["dim"],
        "handle_style": tool.get("handle_style", "straight"),
        "handle_bend_dir": tool.get("handle_bend_dir", "auto"),
        "stl": str(stl_path.relative_to(PROJECT_DIR)),
        "openscad_ok": ok,
        "openscad_errors": errs,
        "spec": spec,
    }
    if not ok:
        return result

    result["mesh"] = validate_mesh(stl_path)

    # Render isometric overview + tip close-up
    iso_png = out_render_dir / f"{tid}_iso.png"
    run_openscad(
        MASTER_SCAD,
        iso_png,
        defines=defines,
        camera="0,0,0,58,0,35,200",
        imgsize=(900, 620),
    )
    result["iso_render"] = str(iso_png.relative_to(PROJECT_DIR))

    if render_detail:
        # Close-up of the working tip from front-3/4 view (x ~ 110)
        tip_png = out_render_dir / f"{tid}_tip.png"
        # Use explicit camera aimed right at the working surface (x=108, y=0, z=7)
        cmd = [
            "openscad", "--backend=manifold", "--render",
            "--imgsize=720,540", "--colorscheme=Tomorrow",
            "--camera=108,0,7,62,0,52,65",
            "-o", str(tip_png),
        ]
        for k, v in defines.items():
            val = f'"{v}"' if isinstance(v, str) else ("true" if v is True else ("false" if v is False else str(v)))
            cmd += ["-D", f"{k}={val}"]
        cmd.append(str(MASTER_SCAD))
        subprocess.run(cmd, env=_openscad_env(), capture_output=True, text=True, check=False)
        result["tip_render"] = str(tip_png.relative_to(PROJECT_DIR))

    return result


def export_plate(scad_path: Path, stl_out: Path, png_out: Path, expected_parts: int | None = None) -> dict[str, Any]:
    ok, errs, _, _ = run_openscad(scad_path, stl_out)
    res: dict[str, Any] = {
        "scad": str(scad_path.relative_to(PROJECT_DIR)),
        "stl": str(stl_out.relative_to(PROJECT_DIR)),
        "openscad_ok": ok,
        "openscad_errors": errs,
    }
    if ok:
        m_info = validate_mesh(stl_out)
        # Verify individual parts on plate do not touch or overlap!
        mesh = trimesh.load(str(stl_out), force="mesh")
        parts = mesh.split(only_watertight=False)
        m_info["component_count"] = int(len(parts))
        if expected_parts is not None:
            m_info["expected_parts"] = int(expected_parts)
            m_info["no_part_collision"] = bool(len(parts) == expected_parts)
            m_info["ok"] = bool(m_info["ok"] and m_info["no_part_collision"])
        res["mesh"] = m_info
        run_openscad(
            scad_path,
            png_out,
            camera="0,0,0,48,0,25,460",
            imgsize=(1400, 1000),
        )
        res["render"] = str(png_out.relative_to(PROJECT_DIR))
    return res


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["prototype", "catalog", "all"], default="prototype")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    presets = json.loads(PRESETS_JSON.read_text())
    report: dict[str, Any] = {"mode": args.mode, "prototype": [], "catalog": [], "plates": {}}

    if args.mode in ("prototype", "all"):
        print("== Exporting & validating 6-tool prototype set ==")
        proto_stl_dir = BUILD_DIR / "stl" / "prototype"
        proto_ren_dir = BUILD_DIR / "renders" / "prototype"
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [
                ex.submit(process_tool, t, proto_stl_dir, proto_ren_dir, True)
                for t in presets["prototype"]
            ]
            for f in futs:
                r = f.result()
                report["prototype"].append(r)
                m = r.get("mesh", {})
                status = "OK" if (r["openscad_ok"] and m.get("ok")) else "FAIL"
                print(
                    f"  [{status}] {r['id']:22s} ext={m.get('extents_mm')} "
                    f"wt={m.get('watertight')} ovh={m.get('severe_overhang_area_mm2')}mm2 "
                    f"bed={m.get('bed_contact_area_mm2')}mm2 "
                    f"strip={r['spec'].get('strip_mm')} area={r['spec'].get('area_mm2')}mm2 "
                    f"flag={r['spec'].get('psa_flag')}"
                )

        # Prototype contact sheets (isometric + tip close-ups)
        iso_imgs = [(r["name"], PROJECT_DIR / r["iso_render"]) for r in report["prototype"] if "iso_render" in r]
        tip_imgs = [(f"{r['name']} (Tip)", PROJECT_DIR / r["tip_render"]) for r in report["prototype"] if "tip_render" in r]
        make_contact_sheet(iso_imgs, BUILD_DIR / "renders" / "contact_sheet_prototype_iso.png", cols=3, title="Prototype Set — Isometric Overview")
        make_contact_sheet(tip_imgs, BUILD_DIR / "renders" / "contact_sheet_prototype_tips.png", cols=3, title="Prototype Set — Working Surface Close-Ups")

        # Prototype plate
        proto_plate_scad = PROJECT_DIR / "plate_prototype.scad"
        if proto_plate_scad.exists():
            print("== Exporting prototype plate ==")
            p_res = export_plate(
                proto_plate_scad,
                BUILD_DIR / "stl" / "plates" / "plate_prototype.stl",
                BUILD_DIR / "renders" / "plate_prototype.png",
                expected_parts=6,
            )
            report["plates"]["prototype"] = p_res
            pm = p_res.get("mesh", {})
            print(f"  plate_prototype: ok={p_res['openscad_ok'] and pm.get('ok')} parts={pm.get('component_count')}/6 ext={pm.get('extents_mm')} mass={pm.get('est_pla_mass_g')}g")

    if args.mode in ("catalog", "all"):
        print("== Exporting & validating full kit catalog ==")
        cat_stl_dir = BUILD_DIR / "stl" / "individual"
        cat_ren_dir = BUILD_DIR / "renders" / "catalog"
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [
                ex.submit(process_tool, t, cat_stl_dir, cat_ren_dir, False)
                for t in presets["catalog"]
            ]
            for f in futs:
                r = f.result()
                report["catalog"].append(r)
                m = r.get("mesh", {})
                status = "OK" if (r["openscad_ok"] and m.get("ok")) else "FAIL"
                print(
                    f"  [{status}] {r['id']:26s} ext={m.get('extents_mm')} "
                    f"wt={m.get('watertight')} ovh={m.get('severe_overhang_area_mm2')}mm2 "
                    f"strip={r['spec'].get('strip_mm')} area={r['spec'].get('area_mm2')}mm2 "
                    f"flag={r['spec'].get('psa_flag')}"
                )

        # Catalog contact sheets (Plate A = first 16, Plate B = remaining 18)
        cat_imgs = [(r["name"], PROJECT_DIR / r["iso_render"]) for r in report["catalog"] if "iso_render" in r]
        make_contact_sheet(cat_imgs[:16], BUILD_DIR / "renders" / "contact_sheet_catalog_a.png", cols=4, title="Complete Kit Catalog — Plate A (Flat, Angled V, Pointed, Rounded, Cylindrical)")
        make_contact_sheet(cat_imgs[16:], BUILD_DIR / "renders" / "contact_sheet_catalog_b.png", cols=6, title="Complete Kit Catalog — Plate B (Convex, Concave, Angled & Offset Handles)")

        # Export full kit plates
        for plate_key, scad_name, exp_n in [
            ("full_kit_a", "plate_full_kit_a.scad", 16),
            ("full_kit_b", "plate_full_kit_b.scad", 18),
        ]:
            psc = PROJECT_DIR / scad_name
            if psc.exists():
                print(f"== Exporting {scad_name} ==")
                p_res = export_plate(
                    psc,
                    BUILD_DIR / "stl" / "plates" / f"plate_{plate_key}.stl",
                    BUILD_DIR / "renders" / f"plate_{plate_key}.png",
                    expected_parts=exp_n,
                )
                report["plates"][plate_key] = p_res
                pm = p_res.get("mesh", {})
                print(f"  plate_{plate_key}: ok={p_res['openscad_ok'] and pm.get('ok')} parts={pm.get('component_count')}/{exp_n} ext={pm.get('extents_mm')} mass={pm.get('est_pla_mass_g')}g")

    report_path = BUILD_DIR / "validation_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2))
    print(f"Report written to {report_path}")

    # Fail exit code if any item failed
    all_items = report["prototype"] + report["catalog"]
    failed = [x["id"] for x in all_items if not (x["openscad_ok"] and x.get("mesh", {}).get("ok"))]
    for pk, pv in report["plates"].items():
        if not (pv["openscad_ok"] and pv.get("mesh", {}).get("ok")):
            failed.append(f"plate:{pk}")
    if failed:
        print(f"FAILED items: {failed}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
