"""Native Bambu Studio X2D (.3mf) packager for Parametric Jar Studio.

Packages build123d Part objects directly into a Bambu Studio 2.9+ compatible .3mf archive:
  - Printer: Bambu Lab X2D 0.4 nozzle (256 x 256 x 260 mm)
  - Process: 0.16mm High Quality @BBL X2D (gyroid infill, 3 walls default)
  - Filaments: 1 filament (single color) OR 2 filaments (both routed to Left Direct-Drive
    Nozzle via AMS per X2D rules, with optional split-by-filament multi-plate layout)
  - Clean automatic plate arrangement (all parts resting flat on Z=0)
"""
import io
import json
import math
import tempfile
import uuid
import zipfile
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import trimesh
from build123d import Part, export_stl

PRESETS_PATH = Path(__file__).resolve().parent / "x2d_presets.json"
BED_X = 256.0
BED_Y = 256.0

# Keys in project_settings.config that are per-filament arrays (1 entry per filament slot)
_FILAMENT_SKIP_KEYS = {"compatible_printers", "compatible_printers_condition", "filament_settings_id", "description"}


def load_x2d_catalog() -> dict:
    """Return the X2D preset template and available filament catalog."""
    return json.loads(PRESETS_PATH.read_text())


def list_filaments() -> list[dict]:
    """Return UI-friendly list of available X2D filaments."""
    cat = load_x2d_catalog()["filaments"]
    return [
        {
            "id": name,
            "short_name": name.split(" @")[0],
            "type": info["type"],
            "default_color": info["default_color"],
        }
        for name, info in cat.items()
    ]


def _part_to_trimesh(part: Part, tolerance: float = 0.04, angular_tolerance: float = 0.18) -> trimesh.Trimesh:
    """Tessellate a build123d Part into a watertight trimesh with clean tolerances for threads & knurls."""
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as tf:
        tmp_path = Path(tf.name)
    try:
        export_stl(part, str(tmp_path), tolerance=tolerance, angular_tolerance=angular_tolerance)
        mesh = trimesh.load(str(tmp_path), file_type="stl", process=True)
        if isinstance(mesh, trimesh.Scene):
            mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))
        return mesh
    finally:
        tmp_path.unlink(missing_ok=True)


def _format_object_model_xml(obj_id: int, obj_uuid: str, mesh: trimesh.Trimesh) -> tuple[bytes, np.ndarray]:
    """Serialize a trimesh into Bambu Studio's 3D/Objects/object_<k>.model XML centered on local origin.

    Returns (xml_bytes, extents_xyz) where vertices are shifted so min=-extents/2, max=+extents/2.
    """
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    vmin = verts.min(axis=0)
    vmax = verts.max(axis=0)
    center = (vmin + vmax) / 2.0
    extents = vmax - vmin
    v_local = verts - center

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        " <resources>",
        f'  <object id="{obj_id}" p:UUID="{obj_uuid}" type="model">',
        "   <mesh>",
        "    <vertices>",
    ]
    lines.extend(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in v_local)
    lines.append("    </vertices>")
    lines.append("    <triangles>")
    lines.extend(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in faces)
    lines.extend([
        "    </triangles>",
        "   </mesh>",
        "  </object>",
        " </resources>",
        "</model>",
    ])
    return ("\n".join(lines) + "\n").encode("utf-8"), extents


def _arrange_plate(items: list[dict], gap: float = 12.0) -> list[tuple[float, float]]:
    """Arrange circular/compact parts cleanly centered on the 256 x 256 mm X2D build plate."""
    if not items:
        return []
    n = len(items)
    # Try simple row first if total width fits nicely inside 230 mm
    widths = [it["extents"][0] for it in items]
    depths = [it["extents"][1] for it in items]
    total_w = sum(widths) + gap * (n - 1)
    if total_w <= BED_X - 24.0:
        x_cursor = (BED_X - total_w) / 2.0
        coords = []
        for w, d in zip(widths, depths):
            coords.append((x_cursor + w / 2.0, BED_Y / 2.0))
            x_cursor += w + gap
        return coords

    # Otherwise 2-row grid centered on the plate
    cols = math.ceil(n / 2)
    rows = [items[:cols], items[cols:]]
    row_hs = [max(it["extents"][1] for it in r) for r in rows if r]
    total_h = sum(row_hs) + gap * (len(row_hs) - 1)
    y_cursor = (BED_Y - total_h) / 2.0
    coords = []
    for r, rh in zip(rows, row_hs):
        rw = sum(it["extents"][0] for it in r) + gap * (len(r) - 1)
        x_cursor = (BED_X - rw) / 2.0
        for it in r:
            coords.append((x_cursor + it["extents"][0] / 2.0, y_cursor + rh / 2.0))
            x_cursor += it["extents"][0] + gap
        y_cursor += rh + gap
    return coords


def _build_project_settings(
    catalog: dict,
    filament_mode: str,
    filament_1: str,
    filament_2: str,
    color_1: str | None,
    color_2: str | None,
    layer_height: float,
    wall_loops: int,
    infill_pct: int,
    seam_position: str,
) -> dict:
    """Construct a complete Bambu Studio X2D project_settings.config dict."""
    cfg = json.loads(json.dumps(catalog["base_project_settings"]))
    fil_db = catalog["filaments"]

    def get_fil(name: str) -> dict:
        if name in fil_db:
            return fil_db[name]
        return next(iter(fil_db.values()))

    f1 = get_fil(filament_1)
    selected = [f1]
    colors = [color_1 or f1["default_color"]]
    if filament_mode == "dual":
        f2 = get_fil(filament_2)
        selected.append(f2)
        colors.append(color_2 or f2["default_color"])

    n_fil = len(selected)
    # Identify every per-filament key by intersecting with selected filament settings
    fil_keys = set()
    for f in selected:
        fil_keys.update(f["settings"].keys())

    # Update every filament-array key in project_settings to match n_fil slots
    for k in fil_keys:
        if k in _FILAMENT_SKIP_KEYS:
            continue
        vals = []
        for f in selected:
            v = f["settings"].get(k)
            if isinstance(v, list):
                vals.append(v[0] if v else "")
            elif v is not None:
                vals.append(v)
            else:
                cur = cfg.get(k)
                vals.append(cur[0] if isinstance(cur, list) and cur else (cur if cur is not None else ""))
        cfg[k] = vals

    # Ensure every single existing 1-element filament_* list in base_cfg matches n_fil length
    for k, v in list(cfg.items()):
        if isinstance(v, list) and len(v) == 1 and (
            k.startswith("filament_")
            or k.startswith("hot_plate_")
            or k.startswith("textured_plate_")
            or k.startswith("cool_plate_")
            or k.startswith("eng_plate_")
            or k.startswith("supertack_plate_")
            or k.startswith("nozzle_temperature")
            or k.startswith("fan_")
            or k.startswith("overhang_fan_")
            or k.startswith("close_fan_")
            or k.startswith("full_fan_")
            or k.startswith("slow_down_")
            or k.startswith("reduce_fan_")
            or k.startswith("pressure_advance")
            or k.startswith("chamber_temperature")
            or k.startswith("activate_air_filtration")
            or k.startswith("during_print_exhaust_fan_speed")
            or k.startswith("complete_print_exhaust_fan_speed")
            or k.startswith("temperature_vitrification")
            or k.startswith("additional_cooling_fan_speed")
        ):
            cfg[k] = [v[0]] * n_fil

    cfg["filament_settings_id"] = [f["name"] for f in selected]
    cfg["filament_type"] = [f["type"] for f in selected]
    cfg["filament_colour"] = colors
    cfg["filament_ids"] = [f"GFA0{i}" for i in range(n_fil)]

    # Process overrides (default: 0.16mm High Quality @BBL X2D, gyroid, 3 walls)
    cfg["printer_settings_id"] = "Bambu Lab X2D 0.4 nozzle"
    cfg["print_settings_id"] = "0.16mm High Quality @BBL X2D"
    cfg["layer_height"] = str(round(layer_height, 2))
    cfg["initial_layer_print_height"] = "0.2"
    cfg["wall_loops"] = str(int(wall_loops))
    cfg["sparse_infill_pattern"] = "gyroid"
    cfg["sparse_infill_density"] = f"{int(infill_pct)}%"
    cfg["seam_position"] = seam_position
    # Keep prime tower off when single filament or split across plates; enable cleanly if dual on 1 plate
    cfg["enable_prime_tower"] = "1" if filament_mode == "dual" else "0"
    cfg["enable_support"] = "0"
    return cfg


def _render_plate_thumbnail(plate_items: list[dict], coords: list[tuple[float, float]], colors: list[str]) -> bytes:
    """Render a crisp top-down plate thumbnail PNG (512x512) for Finder & Bambu Studio preview."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle

    fig, ax = plt.subplots(figsize=(4, 4), dpi=128)
    fig.patch.set_facecolor("#1a1e24")
    ax.set_facecolor("#242a32")
    ax.set_xlim(0, BED_X)
    ax.set_ylim(0, BED_Y)
    ax.set_aspect("equal")
    # Draw X2D 256x256 bed grid
    for g in range(32, int(BED_X), 32):
        ax.axhline(g, color="#333b46", lw=0.6)
        ax.axvline(g, color="#333b46", lw=0.6)
    ax.add_patch(Rectangle((0, 0), BED_X, BED_Y, fill=False, edgecolor="#5b6675", lw=1.5))

    for it, (cx, cy) in zip(plate_items, coords):
        r = max(it["extents"][0], it["extents"][1]) / 2.0
        col = colors[it["extruder"] - 1] if it["extruder"] - 1 < len(colors) else "#6fb3cc"
        ax.add_patch(Circle((cx, cy), r, facecolor=col, edgecolor="#e8edf2", lw=1.4, alpha=0.88))
        ax.text(cx, cy, it["name"].replace("jar_", ""), color="#ffffff", ha="center", va="center", fontsize=8, fontweight="bold")

    ax.set_xticks([])
    ax.set_yticks([])
    plt.subplots_adjust(left=0.04, right=0.96, top=0.96, bottom=0.04)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()


def export_bambu_3mf(
    parts: dict[str, Part],
    out_path: str | Path,
    filament_mode: str = "single",
    filament_1: str = "Bambu PLA Basic @BBL X2D 0.4 nozzle",
    filament_2: str = "Bambu PLA Matte @BBL X2D 0.4 nozzle",
    color_1: str | None = None,
    color_2: str | None = None,
    lid_filament: int = 2,
    insert_filament: int = 2,
    part_extruders: dict[str, int] | None = None,
    plate_layout: str = "single",
    layer_height: float = 0.16,
    wall_loops: int = 3,
    infill_pct: int = 15,
    seam_position: str = "aligned",
    title: str = "Parametric Jar (X2D)",
) -> Path:
    """Write a complete Bambu Studio X2D .3mf file from build123d Part objects."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    catalog = load_x2d_catalog()

    proj_cfg = _build_project_settings(
        catalog=catalog,
        filament_mode=filament_mode,
        filament_1=filament_1,
        filament_2=filament_2,
        color_1=color_1,
        color_2=color_2,
        layer_height=layer_height,
        wall_loops=wall_loops,
        infill_pct=infill_pct,
        seam_position=seam_position,
    )
    if plate_layout == "split_by_filament":
        proj_cfg["enable_prime_tower"] = "0"

    # Build mesh objects & assign extruders (1-based)
    objects = []
    next_id = 1
    for name, shp in parts.items():
        mesh = _part_to_trimesh(shp)
        mesh_id = next_id
        comp_id = next_id + 1
        next_id += 2
        if filament_mode == "dual":
            if part_extruders and name in part_extruders:
                ext = int(part_extruders[name])
            elif name == "jar_lid":
                ext = lid_filament
            elif name == "jar_insert":
                ext = insert_filament
            else:
                ext = 1
        else:
            ext = 1
        mesh_uuid = str(uuid.uuid4())
        comp_uuid = str(uuid.uuid4())
        inst_uuid = str(uuid.uuid4())
        model_xml, extents = _format_object_model_xml(mesh_id, mesh_uuid, mesh)
        objects.append({
            "name": name,
            "mesh_id": mesh_id,
            "comp_id": comp_id,
            "mesh_uuid": mesh_uuid,
            "comp_uuid": comp_uuid,
            "inst_uuid": inst_uuid,
            "obj_path": f"/3D/Objects/object_{comp_id}.model",
            "zip_path": f"3D/Objects/object_{comp_id}.model",
            "xml_bytes": model_xml,
            "extents": extents,
            "face_count": len(mesh.faces),
            "extruder": ext,
        })

    # Group into plates (1 plate or split by filament)
    if filament_mode == "dual" and plate_layout == "split_by_filament":
        plates = [
            [o for o in objects if o["extruder"] == 1],
            [o for o in objects if o["extruder"] == 2],
        ]
        plates = [p for p in plates if p]
    else:
        plates = [objects]

    # Compute plate positions; plate k shifts X by (k-1) * (BED_X + 40) in global 3dmodel space
    plate_stride_x = BED_X + 40.0
    plate_records = []
    for p_idx, p_objs in enumerate(plates, start=1):
        coords = _arrange_plate(p_objs, gap=12.0)
        offset_x = (p_idx - 1) * plate_stride_x
        for obj, (cx, cy) in zip(p_objs, coords):
            obj["plate_id"] = p_idx
            obj["local_xy"] = (cx, cy)
            obj["world_xyz"] = (cx + offset_x, cy, float(obj["extents"][2]) / 2.0)
        plate_records.append((p_idx, p_objs, coords))

    # Build [Content_Types].xml & _rels/.rels & 3D/_rels/3dmodel.model.rels
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n'
        ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n'
        '</Types>\n'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/Metadata/plate_1.png" Id="rel-2" '
        'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>\n'
        '</Relationships>\n'
    )
    model_rels_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for i, obj in enumerate(objects, start=1):
        model_rels_lines.append(
            f' <Relationship Target="{obj["obj_path"]}" Id="rel-{i}" '
            f'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        )
    model_rels_lines.append("</Relationships>\n")

    # Build 3D/3dmodel.model
    today = date.today().isoformat()
    main_model = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">',
        ' <metadata name="Application">BambuStudio-02.09.02.65</metadata>',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        f' <metadata name="CreationDate">{today}</metadata>',
        f' <metadata name="ModificationDate">{today}</metadata>',
        f' <metadata name="Title">{escape(title)}</metadata>',
        ' <metadata name="Thumbnail_Middle">/Metadata/plate_1.png</metadata>',
        " <resources>",
    ]
    for obj in objects:
        main_model.extend([
            f'  <object id="{obj["comp_id"]}" p:UUID="{obj["comp_uuid"]}" type="model">',
            "   <components>",
            f'    <component p:path="{obj["obj_path"]}" objectid="{obj["mesh_id"]}" '
            f'p:UUID="{obj["mesh_uuid"]}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>',
            "   </components>",
            "  </object>",
        ])
    main_model.append(" </resources>")
    main_model.append(f' <build p:UUID="{uuid.uuid4()}">')
    for obj in objects:
        wx, wy, wz = obj["world_xyz"]
        main_model.append(
            f'  <item objectid="{obj["comp_id"]}" p:UUID="{obj["inst_uuid"]}" '
            f'transform="1 0 0 0 1 0 0 0 1 {wx:.5f} {wy:.5f} {wz:.5f}" printable="1"/>'
        )
    main_model.extend([" </build>", "</model>\n"])

    # Build Metadata/model_settings.config
    # Route ALL filaments to Left Direct-Drive nozzle ("1" or "1 1") per X2D rules!
    n_fil = len(proj_cfg["filament_settings_id"])
    fmap_str = " ".join(["1"] * n_fil)
    fvol_str = " ".join(["0"] * n_fil)

    ms_lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    for obj in objects:
        ms_lines.extend([
            f'  <object id="{obj["comp_id"]}">',
            f'    <metadata key="name" value="{escape(obj["name"])}"/>',
            f'    <metadata key="extruder" value="{obj["extruder"]}"/>',
            f'    <metadata face_count="{obj["face_count"]}"/>',
            f'    <part id="{obj["mesh_id"]}" subtype="normal_part" uuid="{obj["mesh_uuid"]}">',
            f'      <metadata key="name" value="{escape(obj["name"])}"/>',
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
            f'      <metadata key="source_file" value="{escape(out_path.name)}"/>',
            '      <metadata key="source_object_id" value="0"/>',
            '      <metadata key="source_volume_id" value="0"/>',
            '      <metadata key="source_offset_x" value="0"/>',
            '      <metadata key="source_offset_y" value="0"/>',
            '      <metadata key="source_offset_z" value="0"/>',
            f'      <mesh_stat face_count="{obj["face_count"]}" edges_fixed="0" degenerate_facets="0" '
            'facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
            "    </part>",
            "  </object>",
        ])
    for p_idx, p_objs, _ in plate_records:
        ms_lines.extend([
            "  <plate>",
            f'    <metadata key="plater_id" value="{p_idx}"/>',
            f'    <metadata key="plater_name" value="Plate {p_idx}"/>',
            '    <metadata key="locked" value="false"/>',
            '    <metadata key="filament_map_mode" value="Auto For Flush"/>',
            f'    <metadata key="filament_maps" value="{fmap_str}"/>',
            f'    <metadata key="filament_volume_maps" value="{fvol_str}"/>',
            f'    <metadata key="thumbnail_file" value="Metadata/plate_{p_idx}.png"/>',
        ])
        for i_idx, obj in enumerate(p_objs):
            ms_lines.extend([
                "    <model_instance>",
                f'      <metadata key="object_id" value="{obj["comp_id"]}"/>',
                '      <metadata key="instance_id" value="0"/>',
                f'      <metadata key="identify_id" value="{100 + p_idx * 10 + i_idx}"/>',
                "    </model_instance>",
            ])
        ms_lines.append("  </plate>")
    ms_lines.extend([
        "  <assemble>",
        *[
            f'   <assemble_item object_id="{obj["comp_id"]}" instance_id="0" '
            f'transform="1 0 0 0 1 0 0 0 1 {obj["world_xyz"][0]:.5f} {obj["world_xyz"][1]:.5f} {obj["world_xyz"][2]:.5f}" '
            'offset="0 0 0" />'
            for obj in objects
        ],
        "  </assemble>",
        "</config>\n",
    ])

    # Write ZIP archive
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("3D/_rels/3dmodel.model.rels", "\n".join(model_rels_lines))
        z.writestr("3D/3dmodel.model", "\n".join(main_model))
        for obj in objects:
            z.writestr(obj["zip_path"], obj["xml_bytes"])
        z.writestr("Metadata/project_settings.config", json.dumps(proj_cfg, indent=4, ensure_ascii=False))
        z.writestr("Metadata/model_settings.config", "\n".join(ms_lines))
        for p_idx, p_objs, coords in plate_records:
            bbox_objs = []
            xs, ys = [], []
            for idx, (obj, (cx, cy)) in enumerate(zip(p_objs, coords)):
                x0, y0 = cx - obj["extents"][0] / 2.0, cy - obj["extents"][1] / 2.0
                x1, y1 = cx + obj["extents"][0] / 2.0, cy + obj["extents"][1] / 2.0
                xs.extend([x0, x1])
                ys.extend([y0, y1])
                bbox_objs.append({
                    "area": round(float(obj["extents"][0] * obj["extents"][1]), 2),
                    "bbox": [round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)],
                    "id": 100 + p_idx * 10 + idx,
                    "layer_height": layer_height,
                    "name": obj["name"],
                })
            plate_json = {
                "bbox_all": [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)] if xs else [0, 0, 0, 0],
                "bbox_objects": bbox_objs,
                "bed_type": "textured_plate",
                "filament_colors": proj_cfg["filament_colour"],
                "filament_ids": proj_cfg["filament_ids"],
                "first_extruder": 0,
                "is_seq_print": False,
                "nozzle_diameter": 0.4,
                "version": 2,
            }
            z.writestr(f"Metadata/plate_{p_idx}.json", json.dumps(plate_json))
            thumb_png = _render_plate_thumbnail(p_objs, coords, proj_cfg["filament_colour"])
            z.writestr(f"Metadata/plate_{p_idx}.png", thumb_png)

    return out_path
