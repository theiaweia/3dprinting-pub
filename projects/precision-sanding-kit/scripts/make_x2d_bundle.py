#!/usr/bin/env python3
"""Rebuild the page's X2D .3mf settings bundle (the <script id="x2dBundle"> block in index.html) from a Studio project.

Usage: python3 -I scripts/make_x2d_bundle.py TEMPLATE.3mf [--write]

TEMPLATE.3mf is a sanding-kit project saved by Bambu Studio (any filament). For each filament in FILAMENTS the
Studio CLI reopens it with that system filament preset and re-exports it, so every setting is written by Studio
itself: the 0.20mm High Quality @BBL X2D process, the X2D 0.4 printer, and a stock Bambu filament that anyone's
Studio recognises. PROCESS_CHANGES are then applied on top (decided with Mike, 2026-12-26) and
different_settings_to_system is recomputed from the list Studio wrote.
Without --write it prints a summary; with --write it replaces the bundle in index.html and saves
presets/x2d_project_settings.json (the base settings, for diffing later).
"""
import glob
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
STUDIO = "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"
PROFILES = "/Applications/BambuStudio.app/Contents/Resources/profiles/BBL"
PROCESS = "0.20mm High Quality @BBL X2D"
BASE_FILAMENT = "Bambu PLA Basic @BBL X2D 0.4 nozzle"
# (system preset, dropdown label, default swatch colour)
FILAMENTS = [
    ("Bambu PLA Basic @BBL X2D 0.4 nozzle", "PLA Basic (default)", "#2C3036"),
    ("Bambu PLA Matte @BBL X2D 0.4 nozzle", "PLA Matte", "#EAE6DC"),
    ("Bambu PLA-CF @BBL X2D 0.4 nozzle", "PLA-CF (stiffest; hardened nozzle)", "#2B2E33"),
    ("Bambu PETG Basic @BBL X2D 0.4 nozzle", "PETG Basic", "#3E6B89"),
    ("Bambu PETG Matte @BBL X2D 0.4 nozzle", "PETG Matte", "#232629"),
    ("Bambu ASA @BBL X2D 0.4 nozzle", "ASA (outdoor / heat)", "#D9D6CE"),
    ("Bambu TPU 95A HF @BBL X2D 0.4 nozzle", "TPU 95A (compliant pad)", "#4F84C4"),
]
# Mike's review of his 0.20 HQ kit project, 2026-12-26.
PROCESS_CHANGES = {
    "enable_support": "0",             # supports only per tool (tree, build plate only) where the tip overhangs
    "brim_type": "no_brim",            # 830-1160 mm2 on the plate holds; a brim leaves a lip on side-printed sanding faces
    "wall_loops": "3",
    "sparse_infill_density": "20%",    # gyroid (preset)
    "support_top_z_distance": "0.25",  # easier support removal
}
# process keys the page's controls write (layer height, walls, infill)
PAGE_KEYS = {"layer_height", "wall_loops", "sparse_infill_density"}


def flatten_filament(name):
    idx = {}
    for f in glob.glob(f"{PROFILES}/filament/*.json"):
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            continue
        if "name" in d:
            idx[d["name"]] = d

    def res(n):
        d, base = idx[n], {}
        for inc in d.get("include", []):
            base.update(res(inc))
        if d.get("inherits"):
            base.update(res(d["inherits"]))
        base.update({k: v for k, v in d.items() if k not in ("inherits", "include")})
        return base

    out = res(name)
    out.update({"name": name, "from": "system"})
    return out


def studio_settings(template, filament, work):
    fj = work / "fil.json"
    fj.write_text(json.dumps(flatten_filament(filament)))
    out = work / "out.3mf"
    subprocess.run([STUDIO, "--load-filaments", str(fj), "--export-3mf", str(out), str(template)],
                   cwd=work, check=True, capture_output=True, timeout=600)
    with zipfile.ZipFile(out) as z:
        cfg = json.loads(z.read("Metadata/project_settings.config"))
    if cfg["filament_settings_id"] != [filament]:
        sys.exit(f"Studio did not take {filament}: {cfg['filament_settings_id']}")
    return cfg


def norm(v):
    return [str(x) for x in v] if isinstance(v, list) else [str(v)]


def main():
    template, write = Path(sys.argv[1]), "--write" in sys.argv
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        outs = {f: studio_settings(template, f, work) for f, _, _ in FILAMENTS}
    base = outs[BASE_FILAMENT]
    if base.get("print_settings_id") != PROCESS:
        sys.exit(f"template process is {base.get('print_settings_id')}, expected {PROCESS}")
    # keys whose value depends on the filament: anything that differs between the Studio outputs
    fil_keys = sorted({k for c in outs.values() for k in c if c.get(k) != base.get(k)} | {"filament_settings_id", "filament_ids", "filament_type", "filament_vendor"})
    # System values = what Studio wrote, minus the keys Studio itself lists as changed. The CLI export lists
    # enable_support (on in the template) and enable_prime_tower (it turns the tower off for one filament);
    # the preset's own values for those two are off and on.
    listed = set(filter(None, base["different_settings_to_system"][0].split(";")))
    known = {"enable_support": "0", "enable_prime_tower": "1"}
    if listed - set(known):
        sys.exit(f"template has process changes this script does not know the system value of: {sorted(listed - set(known))}")
    fil_keys = [k for k in fil_keys if k != "different_settings_to_system"]
    skip = set(fil_keys) | {"different_settings_to_system", "name", "from", "version", "inherits_group"}
    system_process = {k: norm(known[k]) if k in known else norm(v) for k, v in base.items() if k not in skip}
    base.update(PROCESS_CHANGES)
    base["different_settings_to_system"] = [";".join(sorted(k for k, v in system_process.items() if norm(base[k]) != v)), "", ""]
    # the page only needs system values for what differs now and what its controls change
    system_process = {k: v for k, v in system_process.items() if norm(base[k]) != v or k in PAGE_KEYS}
    bundle = {
        "process": PROCESS,
        "base_project_settings": base,
        "system_process": system_process,
        "filaments": [{"id": f, "label": lab, "type": outs[f]["filament_type"][0], "default_color": col,
                       "settings": {k: outs[f][k] for k in fil_keys if k in outs[f]}} for f, lab, col in FILAMENTS],
    }
    print("process diffs vs system:", base["different_settings_to_system"][0])
    print("filament keys:", len(fil_keys), "| bundle bytes:", len(json.dumps(bundle, separators=(",", ":"))))
    for f in bundle["filaments"]:
        print(f"  {f['id']}: {f['type']}, ids {f['settings'].get('filament_ids')}")
    if write:
        html_path = HERE / "index.html"
        html = html_path.read_text()
        blob = json.dumps(bundle, separators=(",", ":")).replace("</", "<\\/")
        new, n = re.subn(r'(<script id="x2dBundle" type="application/json">).*?(</script>)', lambda m: m.group(1) + blob + m.group(2), html, flags=re.S)
        if n != 1:
            sys.exit("x2dBundle block not found")
        html_path.write_text(new)
        (HERE / "presets" / "x2d_project_settings.json").write_text(json.dumps(base, indent=1, sort_keys=True) + "\n")
        print("wrote index.html bundle and presets/x2d_project_settings.json")


if __name__ == "__main__":
    main()
