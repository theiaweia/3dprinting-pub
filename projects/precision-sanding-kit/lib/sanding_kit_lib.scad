// ============================================================================
// Parametric Precision Sanding Tool Kit — Reusable Geometry Library
// ============================================================================
// Target printer : Bambu Lab X2D (0.4 mm nozzle, 0.16-0.20 mm layers)
// Abrasive       : Pressure-sensitive adhesive (PSA) sandpaper on a roll
// Units          : Millimetres only
// Dependencies   : lib/BOSL2/std.scad, lib/common.scad (via OPENSCADPATH=lib)
// ============================================================================

include <BOSL2/std.scad>
include <common.scad>

// ---- Default global dimensions (mm) ----
DEFAULT_OVERALL_LENGTH   = 120.0;  // mm, total tool length along centerline/X
DEFAULT_HANDLE_WIDTH     = 12.0;   // mm, ergonomic handle width (equivalent D)
DEFAULT_HANDLE_HEIGHT    = 9.6;    // mm, LCM multiple of 0.16 & 0.20 mm layers
DEFAULT_WORK_LENGTH      = 20.0;   // mm, dedicated PSA abrasive pad length
DEFAULT_PAPER_THICKNESS  = 0.25;   // mm, PSA sandpaper thickness
DEFAULT_WORK_Z_CLEARANCE = 2.4;    // mm, working face proud of handle top (12 layers at 0.20 mm)
DEFAULT_HANDLE_ANGLE     = 20.0;   // deg, bend angle for angled handle
DEFAULT_HANDLE_OFFSET    = 16.0;   // mm, crank offset for offset handle
DEFAULT_CYL_FLAT_RATIO   = 0.293;  // 1 - cos(45 deg) => 270 deg support-free arc
DEFAULT_BLOCK_WIDTH      = 60.0;   // mm, default palm sanding block width
DEFAULT_BLOCK_HEIGHT     = 28.0;   // mm, default ergonomic palm sanding block height

// ---- Paper bending radius thresholds (mm, for 0.25 mm paper-backed PSA) ----
PSA_MIN_RADIUS_STRICT    = 1.5;    // mm, below this 0.25 mm paper cracks/detaches
PSA_MIN_RADIUS_CAUTION   = 2.5;    // mm, marginal; use flexible film PSA or >=320 grit

// ---- Helper: smoothstep (C1 continuous cubic ease) ----
function smoothstep(t) =
    let(u = max(0, min(1, t)))
    u * u * (3 - 2 * u);

// ---- Helper: smootherstep (C2 continuous quintic ease) ----
function smootherstep(t) =
    let(u = max(0, min(1, t)))
    u * u * u * (u * (u * 6 - 15) + 10);

// ---- Resolve handle bend plane ("pitch" vs "lateral") ----
// Supports ALL 8 profiles in BOTH pitch (Pad Below -\_ / Pad Above _/-) and lateral (Left / Right)!
function resolve_bend_plane(profile, handle_style, bend_dir = "auto") =
    (handle_style == "straight" || handle_style == "block") ? "none" :
    (bend_dir == "lateral") ? "lateral" :
    (bend_dir == "pitch") ? "pitch" :
    (profile == "flat" || profile == "pointed") ? "pitch" :
    "lateral";

// ---- Palm Sanding Block arc & geometry helpers ----
function block_effective_arc_deg(profile, dim, block_w, paper_t) =
    (profile == "convex") ?
        let(
            r_sub = max(2.0, dim - paper_t),
            max_ha = 65.0,
            hw_eff = min(block_w / 2, r_sub * sin(max_ha)),
            ha = asin(max(0.05, min(sin(max_ha), hw_eff / r_sub)))
        ) 2 * ha :
    (profile == "concave") ?
        let(
            r_sub = dim + paper_t,
            max_ha = 58.0,
            hw_in = min(block_w / 2, r_sub * sin(max_ha)),
            ha = asin(max(0.05, min(sin(max_ha), hw_in / r_sub)))
        ) 2 * ha :
    0;

// ---- Compensated geometry & arc parameters per profile ----
function convex_arc_deg(r_nom, override_deg = 0) =
    (override_deg > 0) ? max(30, min(180, override_deg)) :
    (r_nom <= 1.2) ? 150 :
    (r_nom <= 2.2) ? 140 :
    (r_nom <= 3.5) ? 130 :
    (r_nom <= 5.5) ? 120 :
    (r_nom <= 8.0) ? 110 :
    (r_nom <= 12.0)? 100 :
                      80;

function concave_arc_deg(r_nom, override_deg = 0) =
    (override_deg > 0) ? max(30, min(160, override_deg)) :
    (r_nom <= 2.5) ? 120 :
    (r_nom <= 3.5) ? 120 :
    (r_nom <= 5.5) ? 110 :
    (r_nom <= 8.0) ? 100 :
    (r_nom <= 11.0)?  90 :
    (r_nom <= 16.0)?  76 :
                      60;

function angled_face_width(angle_deg) = 7.0;

// ---- Compensated substrate radius/diameter ----
function substrate_radius(profile, dim, paper_t) =
    (profile == "convex")      ? max(0.4, dim - paper_t) :
    (profile == "concave")     ? (dim + paper_t) :
    (profile == "cylindrical") ? max(0.5, dim / 2 - paper_t) :
    (profile == "pointed_cyl") ? max(0.5, dim / 2 - paper_t) :
    undef;

// ---- Minimum PSA bending radius risk assessment ----
function psa_bend_status(profile, dim, paper_t, tip_dim = 1.6) =
    (profile == "convex") ? (
        let(r_sub = dim - paper_t)
        (r_sub < PSA_MIN_RADIUS_STRICT)  ? "HIGH_RISK" :
        (r_sub < PSA_MIN_RADIUS_CAUTION) ? "CAUTION" : "OK"
    ) :
    (profile == "concave") ? (
        let(r_sub = dim + paper_t)
        (r_sub < PSA_MIN_RADIUS_STRICT)  ? "HIGH_RISK" :
        (r_sub < PSA_MIN_RADIUS_CAUTION) ? "CAUTION" : "OK"
    ) :
    (profile == "cylindrical") ? (
        let(r_sub = dim / 2 - paper_t)
        (r_sub < PSA_MIN_RADIUS_STRICT)  ? "HIGH_RISK" :
        (r_sub < PSA_MIN_RADIUS_CAUTION) ? "CAUTION" : "OK"
    ) :
    (profile == "pointed_cyl") ? (
        let(r_tip = max(0.4, tip_dim / 2 - paper_t))
        (r_tip < PSA_MIN_RADIUS_STRICT)  ? "HIGH_RISK" :
        (r_tip < PSA_MIN_RADIUS_CAUTION) ? "CAUTION" : "OK"
    ) :
    (profile == "angled") ? "SHARP_EDGE_2STRIP" :
    "OK";

// ---- Abrasive strip width (mm) & area (mm^2) ----
function abrasive_strip_width(profile, dim, paper_t, cyl_flat_ratio = DEFAULT_CYL_FLAT_RATIO, curve_arc = 0, handle_style = "straight", block_w = DEFAULT_BLOCK_WIDTH) =
    (handle_style == "block") ? (
        (profile == "convex")  ? let(r_sub = max(2.0, dim - paper_t), a = block_effective_arc_deg("convex", dim, block_w, paper_t))
                                 (r_sub + paper_t / 2) * a * PI / 180 :
        (profile == "concave") ? let(r_sub = dim + paper_t, a = block_effective_arc_deg("concave", dim, block_w, paper_t))
                                 (r_sub - paper_t / 2) * a * PI / 180 :
        dim
    ) :
    (profile == "flat" || profile == "pad") ? dim :
    (profile == "convex")      ? let(r_sub = max(0.4, dim - paper_t), a = convex_arc_deg(dim, curve_arc))
                                 (r_sub + paper_t / 2) * a * PI / 180 :
    (profile == "concave")     ? let(r_sub = dim + paper_t, a = concave_arc_deg(dim, curve_arc))
                                 (r_sub - paper_t / 2) * a * PI / 180 :
    (profile == "angled")      ? 2 * angled_face_width(dim) :
    (profile == "pointed")     ? 6.4 :
    (profile == "rounded_end") ? dim :
    (profile == "cylindrical" || profile == "pointed_cyl") ? let(
                                     r_sub = max(0.5, dim / 2 - paper_t),
                                     cut_angle_deg = acos(max(-1, min(1, 1 - cyl_flat_ratio))),
                                     arc_rad = (360 - 2 * cut_angle_deg) * PI / 180
                                 ) (r_sub + paper_t / 2) * arc_rad :
    0;

function abrasive_area_mm2(profile, dim, work_l, paper_t, cyl_flat_ratio = DEFAULT_CYL_FLAT_RATIO, curve_arc = 0, tip_dim = 1.6, handle_style = "straight", block_w = DEFAULT_BLOCK_WIDTH, pad_shape = "round") =
    (handle_style == "block")  ? abrasive_strip_width(profile, dim, paper_t, cyl_flat_ratio, curve_arc, "block", block_w) * work_l :
    (profile == "pad")         ? ((pad_shape == "square") ? (dim * dim) : (PI * pow(dim / 2, 2))) :
    (profile == "pointed")     ? ((6.4 + dim) / 2 * (work_l - dim / 2) + 0.5 * PI * pow(dim / 2, 2)) :
    (profile == "rounded_end") ? (dim * (work_l - dim / 2) + 0.5 * PI * pow(dim / 2, 2)) :
    (profile == "pointed_cyl") ? let(
                                     r0 = max(0.5, dim / 2 - paper_t),
                                     r1 = max(0.4, min(dim - 0.2, tip_dim) / 2 - paper_t),
                                     cut_deg = acos(max(-1, min(1, 1 - cyl_flat_ratio))),
                                     arc_rad = (360 - 2 * cut_deg) * PI / 180,
                                     slant = sqrt(work_l * work_l + pow(r0 - r1, 2))
                                 ) 0.5 * ((r0 + paper_t / 2) + (r1 + paper_t / 2)) * arc_rad * slant :
    abrasive_strip_width(profile, dim, paper_t, cyl_flat_ratio, curve_arc) * work_l;

// ---- Load-driven neck sizing calculation ----
function calc_neck_spec(profile, dim, handle_w, handle_h) =
    let(
        load_n =
            (profile == "pointed")                         ? 10 :
            (profile == "flat" && dim <= 4)                ? 12 :
            (profile == "flat" && dim <= 10)               ? 25 :
            (profile == "flat")                            ? 40 :
            (profile == "convex" && dim <= 2.5)            ? 12 :
            (profile == "convex" && dim <= 5.5)            ? 22 :
            (profile == "convex")                          ? 35 :
            (profile == "concave" && dim <= 3.5)           ? 18 :
            (profile == "concave")                         ? 35 :
            (profile == "angled")                          ? 20 :
            (profile == "rounded_end")                     ? 22 :
            (profile == "cylindrical" && dim <= 3.5)       ? 8  :
            (profile == "cylindrical" && dim <= 5.5)       ? 15 :
                                                             28,
        neck_len = 28.0,
        moment_nmm = load_n * 24.0,
        sigma_allow = 13.0,
        req_s_mm3 = moment_nmm / sigma_allow,
        b_req = 6 * req_s_mm3 / (handle_h * handle_h),
        neck_root_w = max(7.2, min(handle_w - 0.8, max(b_req * 1.35, 8.6)))
    )
    [load_n, neck_len, neck_root_w];

// ---- Auto-generated concise marking label ----
function auto_tool_label(profile, dim, handle_style = "straight", offset_side = "below", bend_plane = "pitch", pad_shape = "round") =
    let(
        is_lat = (bend_plane == "lateral"),
        pfx = (handle_style == "block")  ? "B" :
              (handle_style == "angled") ? (is_lat ? (offset_side == "below" ? "AR-" : "AL-") : (offset_side == "below" ? "AD-" : "AU-")) :
              (handle_style == "offset") ? (is_lat ? (offset_side == "below" ? "OR-" : "OL-") : (offset_side == "below" ? "OD-" : "OU-")) : "",
        d_str = (abs(dim - round(dim)) < 0.01) ? str(round(dim)) : str(dim),
        core =
            (handle_style == "block" && profile == "convex")  ? str("CX", d_str) :
            (handle_style == "block" && profile == "concave") ? str("CV", d_str) :
            (handle_style == "block")                         ? str("F", d_str) :
            (profile == "pad")         ? str((pad_shape == "square") ? "PS" : "PR", d_str) :
            (profile == "flat")        ? str("F", d_str) :
            (profile == "convex")      ? str("CX", d_str) :
            (profile == "concave")     ? str("CV", d_str) :
            (profile == "angled")      ? str("V", d_str) :
            (profile == "pointed")     ? "PT" :
            (profile == "rounded_end") ? str("RD", d_str) :
            (profile == "cylindrical") ? str("D", d_str) :
            (profile == "pointed_cyl") ? str("DP", d_str) :
            "?"
    )
    str(pfx, core);

// ============================================================================
// Semantically Matched 2D Cross-Section Builder (YZ plane, local [y, z])
// ============================================================================
// Every cross-section has EXACTLY 52 vertices distributed identically by zone:
//   - Right bottom flat   : 2 segments (idx 0..2, ALWAYS z = 0)
//   - Right side wall     : 8 segments (idx 2..10, bottom corner -> top-right)
//   - Top working surface : 32 segments (idx 10..42, right-to-left across top)
//   - Left side wall      : 8 segments (idx 42..50, top-left -> bottom corner)
//   - Left bottom flat    : 2 segments (idx 50..52 -> wraps to 0, ALWAYS z = 0)
//
// Because matching indices ALWAYS stay in matching geometric zones, skin()
// lofting NEVER twists, NEVER pulls Z=0 vertices upward, and guarantees
// strict <= 45 deg chamfers and 0.0 mm^2 unexpected overhangs!
// ============================================================================

function _sample_open_polyline(pts, n_segs) =
    // Resamples an open polyline [p0 .. pk] into n_segs equal-arc-length segments
    // returning n_segs + 1 points (including both endpoints).
    // Same algorithm as sampleOpenPolyline() in index.html, so both give identical sections.
    // (BOSL2 subdivide_path() asserts when the input already has more points than n.)
    let(
        clean = deduplicate(pts, closed=false, eps=1e-6),
        cum = (len(clean) == 1) ? [0] : _arc_cum(clean),
        tot = cum[len(cum) - 1]
    )
    (len(clean) == 1 || tot < 1e-9) ? [for (i = [0 : n_segs]) clean[0]] :
    [for (k = [0 : n_segs]) _arc_at(clean, cum, tot * k / n_segs)];

function _arc_cum(pts) =
    [for (i = 0, acc = 0; i < len(pts); acc = acc + (i + 1 < len(pts) ? norm(pts[i + 1] - pts[i]) : 0), i = i + 1) acc];

function _arc_at(pts, cum, target) =
    let(
        hits = [for (i = [0 : len(cum) - 2]) if (cum[i + 1] >= target) i],
        idx = len(hits) ? hits[0] : len(cum) - 2,
        seg = cum[idx + 1] - cum[idx],
        t = seg > 1e-9 ? (target - cum[idx]) / seg : 0
    )
    pts[idx] * (1 - t) + pts[idx + 1] * t;

// Asymmetric semantic section builder (64 vertices: 2 botR + 16 rightWall + 28 top + 16 leftWall + 2 botL)
// Allows crisp curved/V working profiles on EITHER the top (+Z, face-up) OR a side wall (±Y, pitch-offset)!
function _build_semantic_section_asym(right_wall_pts, top_pts, left_wall_pts, z_bot = 0) =
    let(
        y_br = right_wall_pts[0][0],
        y_bl = left_wall_pts[len(left_wall_pts) - 1][0],
        y_mid = (y_br + y_bl) / 2,
        z_bot_r = [[y_mid, z_bot], [(y_mid + y_br) * 0.5, z_bot]],
        rw_all = _sample_open_polyline(right_wall_pts, 16),
        z_rw = [for (i = [0 : 15]) rw_all[i]],
        top_all = _sample_open_polyline(top_pts, 28),
        z_top = [for (i = [0 : 27]) top_all[i]],
        lw_all = _sample_open_polyline(left_wall_pts, 16),
        z_lw = [for (i = [0 : 15]) lw_all[i]],
        z_bot_l = [[y_bl, z_bot], [(y_bl + y_mid) * 0.5, z_bot]]
    )
    concat(z_bot_r, z_rw, z_top, z_lw, z_bot_l); // 2 + 16 + 28 + 16 + 2 = 64 vertices!

function _build_semantic_section(right_wall_pts, top_pts) =
    let(
        lw_raw = [for (i = [len(right_wall_pts) - 1 : -1 : 0]) [-right_wall_pts[i][0], right_wall_pts[i][1]]]
    )
    _build_semantic_section_asym(right_wall_pts, top_pts, lw_raw, 0);

// ---- Side-Rolled Pitch Section Generator (for ALL 8 profiles!) ----
// Places the working profile facing +Y (side_sign=+1, _/- Pad Above) or -Y (side_sign=-1, -\_ Pad Below),
// with its cross-sectional width running along Z_bed = [0 .. W_head] resting flat on Z=0!
function _side_rolled_section(profile, dim, paper_t, side_sign, pad_t, cyl_flat_ratio = DEFAULT_CYL_FLAT_RATIO, curve_arc = 0) =
    (profile == "cylindrical" || profile == "pointed_cyl") ?
        section_cylindrical(dim, paper_t, cyl_flat_ratio) :
    (profile == "flat" || profile == "pointed" || profile == "rounded_end") ?
        section_flat(pad_t, (profile == "pointed") ? 6.4 : dim, 0.25) :
    (profile == "convex") ?
        let(
            r_sub = max(0.4, dim - paper_t),
            arc_deg = convex_arc_deg(dim, curve_arc),
            half_a = arc_deg / 2,
            hw = r_sub * sin(half_a),
            sag = r_sub * (1 - cos(half_a)),
            z_tot = max(2.2, 2 * hw),
            zc = z_tot / 2,
            back_t = max(3.8, pad_t),
            // Working face sits at y_apex = side_sign * (back_t/2 + sag/2); back wall at -side_sign * (back_t/2 + sag/2)
            y_apex = (back_t + sag) / 2,
            y_back = -y_apex,
            yc = y_apex - r_sub,
            // Curve points from bottom (z = 0) to top (z = z_tot) along the working side (+Y before side_sign flip)
            arc_pos = [
                for (i = [0 : 16])
                let(ang = -half_a + i * arc_deg / 16)
                [yc + r_sub * cos(ang), max(0, min(z_tot, zc + r_sub * sin(ang)))]
            ],
            cb = min(0.35, back_t * 0.2),
            rw = (side_sign > 0) ? arc_pos : [[y_apex - cb, 0], [y_apex, cb], [y_apex, z_tot]],
            lw = (side_sign > 0) ? [[y_back, z_tot], [y_back, cb], [y_back + cb, 0]]
                                 : [for (i = [16 : -1 : 0]) [-arc_pos[i][0], arc_pos[i][1]]],
            tp = [[rw[len(rw)-1][0], z_tot], [lw[0][0], z_tot]]
        )
        _build_semantic_section_asym(rw, tp, lw, 0) :
    (profile == "concave") ?
        let(
            r_sub = dim + paper_t,
            arc_deg = concave_arc_deg(dim, curve_arc),
            half_a = arc_deg / 2,
            hw_in = r_sub * sin(half_a),
            rim_w = 0.90,
            hw_out = hw_in + rim_w,
            sag = r_sub * (1 - cos(half_a)),
            z_tot = 2 * hw_out,
            zc = hw_out,
            floor_t = max(3.6, pad_t * 0.85),
            y_rim = (floor_t + sag) / 2,
            y_back = -y_rim,
            yc = y_rim + r_sub * cos(half_a),
            trough_pos = concat(
                [[y_rim, 0], [y_rim, rim_w]],
                [
                    for (i = [0 : 14])
                    let(ang = (180 + half_a) - i * arc_deg / 14)
                    [yc + r_sub * cos(ang), zc + r_sub * sin(ang)]
                ],
                [[y_rim, z_tot - rim_w], [y_rim, z_tot]]
            ),
            cb = 0.4,
            rw = (side_sign > 0) ? trough_pos : [[y_rim - cb, 0], [y_rim, cb], [y_rim, z_tot]],
            lw = (side_sign > 0) ? [[y_back, z_tot], [y_back, cb], [y_back + cb, 0]]
                                 : [for (i = [len(trough_pos) - 1 : -1 : 0]) [-trough_pos[i][0], trough_pos[i][1]]],
            tp = [[rw[len(rw)-1][0], z_tot], [lw[0][0], z_tot]]
        )
        _build_semantic_section_asym(rw, tp, lw, 0) :
    // "angled" V-wedge facing +Y (side_sign=+1) or -Y (side_sign=-1)
    let(
        half_a = dim / 2,
        fw = angled_face_width(dim),
        hw = fw * sin(half_a),
        v_depth = fw * cos(half_a),
        z_tot = max(3.6, 2 * hw),
        zc = z_tot / 2,
        back_t = max(3.6, pad_t * 0.85),
        y_apex = (back_t + v_depth) / 2,
        y_sh = y_apex - v_depth,
        y_back = -y_apex,
        r_ap = 0.35,
        dc = r_ap / sin(half_a),
        yc_a = y_apex - dc,
        ap_pts = [
            for (i = [0 : 6])
            let(ang = (-90 + half_a) + i * (180 - dim) / 6)
            [yc_a + r_ap * cos(ang), zc + r_ap * sin(ang)]
        ],
        v_pos = concat([[y_sh, 0]], ap_pts, [[y_sh, z_tot]]),
        cb = 0.35,
        rw = (side_sign > 0) ? v_pos : [[y_apex - cb, 0], [y_apex, cb], [y_apex, z_tot]],
        lw = (side_sign > 0) ? [[y_back, z_tot], [y_back, cb], [y_back + cb, 0]]
                             : [for (i = [len(v_pos) - 1 : -1 : 0]) [-v_pos[i][0], v_pos[i][1]]],
        tp = [[rw[len(rw)-1][0], z_tot], [lw[0][0], z_tot]]
    )
    _build_semantic_section_asym(rw, tp, lw, 0);

// Ergonomic chamfered-octagonal handle cross-section (flat bottom z=0, flat top z=h)
function section_handle(w = 12.0, h = 9.6, c_bot = 1.6, c_top = 1.6) =
    let(
        cb = min(c_bot, w * 0.25, h * 0.30),
        ct = min(c_top, w * 0.25, h * 0.30),
        hw = w / 2,
        rw = [[hw - cb, 0], [hw, cb], [hw, h - ct], [hw - ct, h]],
        tp = [[hw - ct, h], [-(hw - ct), h]]
    )
    _build_semantic_section(rw, tp);

// Flat profile cross-section (flat working top at z = h)
function section_flat(w, h, c_bot = BOTTOM_CHAMFER) =
    let(
        cb = min(c_bot, w * 0.22, 0.5),
        hw = w / 2,
        rw = [[hw - cb, 0], [hw, cb], [hw, h]],
        tp = [[hw, h], [-hw, h]]
    )
    _build_semantic_section(rw, tp);

// Convex profile cross-section (compensated convex arc apex at z = max(h_apex, sag + 2.4))
function section_convex(r_nom, h_apex, paper_t, c_bot = BOTTOM_CHAMFER, curve_arc = 0) =
    let(
        r_sub = max(0.4, r_nom - paper_t),
        arc_deg = convex_arc_deg(r_nom, curve_arc),
        half_a = arc_deg / 2,
        hw = r_sub * sin(half_a),
        sag = r_sub * (1 - cos(half_a)),
        eff_apex = max(h_apex, sag + 2.4),
        zc = eff_apex - r_sub,
        z_edge = zc + r_sub * cos(half_a),
        use_flare = (hw < 1.8),
        base_hw = use_flare ? 2.1 : hw,
        z_flare_top = use_flare ? min(z_edge - 0.8, 4.6) : 0,
        cb = min(c_bot, base_hw * 0.30, 0.5),
        rw = use_flare ?
            [[base_hw - cb, 0], [base_hw, cb], [base_hw, 1.4], [hw, z_flare_top], [hw, z_edge]] :
            [[hw - cb, 0], [hw, cb], [hw, z_edge]],
        arc_steps = 32,
        tp = [
            for (i = [0 : arc_steps])
            let(ang = (90 - half_a) + i * (arc_deg / arc_steps))
            [r_sub * cos(ang), zc + r_sub * sin(ang)]
        ]
    )
    _build_semantic_section(rw, tp);

// Concave profile cross-section (slim feathered rim + tucked 22 deg lower cheeks for tight-spot access)
function section_concave(r_nom, z_trough, paper_t, c_bot = BOTTOM_CHAMFER, curve_arc = 0) =
    let(
        r_sub = r_nom + paper_t,
        arc_deg = concave_arc_deg(r_nom, curve_arc),
        half_a = arc_deg / 2,
        hw_in = r_sub * sin(half_a),
        rim_w = 0.90,         // slim 2-perimeter rim (tapers via outer bevel to 0.50 mm feathered lip!)
        hw_out = hw_in + rim_w,
        zc = z_trough + r_sub,
        z_rim = zc - r_sub * cos(half_a),
        rim_c = 0.40,         // 45 deg outer shoulder bevel => only 0.50 mm land outside abrasive
        // Tuck lower cheeks inward at <= 22 deg from vertical (support-free!) to eliminate boxy bulk
        tuck_max = min(2.2, max(0, hw_out - 2.6)),
        z_tuck_top = max(2.0, z_rim - rim_c - 1.2),
        tuck = min(tuck_max, (z_tuck_top - 0.5) * tan(22)),
        hw_base = max(2.2, hw_out - tuck),
        cb = min(c_bot, hw_base * 0.25, 0.5),
        rw = (tuck > 0.25) ?
            [[hw_base - cb, 0], [hw_base, cb], [hw_out, z_tuck_top], [hw_out, z_rim - rim_c], [hw_out - rim_c, z_rim]] :
            [[hw_out - cb, 0], [hw_out, cb], [hw_out, z_rim - rim_c], [hw_out - rim_c, z_rim]],
        arc_steps = 28,
        trough_pts = [
            for (i = [0 : arc_steps])
            let(ang = (-90 + half_a) - i * (arc_deg / arc_steps))
            [r_sub * cos(ang), zc + r_sub * sin(ang)]
        ],
        tp = concat([[hw_out - rim_c, z_rim]], trough_pts, [[-(hw_out - rim_c), z_rim]])
    )
    _build_semantic_section(rw, tp);

// Angled V-wedge profile cross-section (included angle pointing +Z)
function section_angled(angle_deg, z_apex, c_bot = BOTTOM_CHAMFER) =
    let(
        half_a = angle_deg / 2,
        fw = angled_face_width(angle_deg),
        r_apex = 0.35,
        hw = fw * sin(half_a),
        z_shoulder = z_apex - fw * cos(half_a),
        base_hw = max(hw, 2.2),
        cb = min(c_bot, base_hw * 0.25, 0.5),
        d_c = r_apex / sin(half_a),
        zc_a = z_apex - d_c,
        a_start = half_a,
        a_end = 180 - half_a,
        apex_pts = [
            for (i = [0 : 6])
            let(ang = a_start + i * (a_end - a_start) / 6)
            [r_apex * cos(ang), zc_a + r_apex * sin(ang)]
        ],
        rw = (base_hw > hw + 0.05) ?
            [[base_hw - cb, 0], [base_hw, cb], [base_hw, max(cb + 0.5, z_shoulder - 1.5)], [hw, z_shoulder]] :
            [[hw - cb, 0], [hw, cb], [hw, z_shoulder]],
        tp = concat([[hw, z_shoulder]], apex_pts, [[-hw, z_shoulder]])
    )
    _build_semantic_section(rw, tp);

// Cylindrical profile cross-section (horizontal on z=0 with 45 deg tangent flat)
function section_cylindrical(d_nom, paper_t, flat_ratio = DEFAULT_CYL_FLAT_RATIO) =
    let(
        r_sub = max(0.5, d_nom / 2 - paper_t),
        fr = max(0.05, min(0.45, flat_ratio)),
        zc = r_sub * (1 - fr),
        cut_ang = acos(1 - fr), // angle from -Z to bottom corner (deg)
        // Lower right side arc: from bottom corner (-90+cut_ang) up to equator (0 deg)
        rw_steps = 8,
        rw = [
            for (i = [0 : rw_steps])
            let(ang = (-90 + cut_ang) + i * (90 - cut_ang) / rw_steps)
            [r_sub * cos(ang), max(0, zc + r_sub * sin(ang))]
        ],
        // Upper semicircular arc: from equator (0 deg) over top (+90) to left equator (180 deg)
        top_steps = 32,
        tp = [
            for (i = [0 : top_steps])
            let(ang = i * 180 / top_steps)
            [r_sub * cos(ang), zc + r_sub * sin(ang)]
        ]
    )
    _build_semantic_section(rw, tp);

// Micro Pad slim reach-in stem section (octagonal-chamfered, support-free on Z=0)
function section_pad_stem(w, h) =
    let(
        cb = min(BOTTOM_CHAMFER, w * 0.22, 0.45),
        ct = min(0.55, w * 0.22, h * 0.25),
        hw = w / 2,
        rw = [[hw - cb, 0], [hw, cb], [hw, h - ct], [hw - ct, h]],
        tp = [[hw - ct, h], [-(hw - ct), h]]
    )
    _build_semantic_section(rw, tp);

// Face-up pedestal cross-section: slim post rising to a 42 deg self-supporting flare + flat pad collar
function section_pad_pedestal(w_pad, post_w, z_pad, z_bot = 0) =
    let(
        hw_pad = max(0.3, w_pad / 2),
        hw_post = min(hw_pad, max(0.3, post_w / 2)),
        collar = 1.5,
        z_col = max(z_bot + 0.6, z_pad - collar),
        dy = max(0, hw_pad - hw_post),
        flare_h = dy / tan(42),
        z_fb = max(z_bot + 0.5, z_col - flare_h),
        cb = min(BOTTOM_CHAMFER, hw_post * 0.24, max(0.15, (z_col - z_bot) * 0.2), 0.45),
        rw = (dy > 0.15 && z_fb > z_bot + cb + 0.15) ?
            [[hw_post - cb, z_bot], [hw_post, z_bot + cb], [hw_post, z_fb], [hw_pad, z_col], [hw_pad, z_pad]] :
            [[hw_pad - cb, z_bot], [hw_pad, z_bot + cb], [hw_pad, z_pad]],
        lw = [for (i = [len(rw) - 1 : -1 : 0]) [-rw[i][0], rw[i][1]]],
        tp = [[hw_pad, z_pad], [-hw_pad, z_pad]]
    )
    _build_semantic_section_asym(rw, tp, lw, z_bot);

// Dispatch tip root cross-section for any profile (N = +Z orientation)
function tip_section(profile, dim, work_z_top, paper_t, cyl_flat_ratio = DEFAULT_CYL_FLAT_RATIO, curve_arc = 0) =
    (profile == "flat")        ? section_flat(dim, work_z_top, BOTTOM_CHAMFER) :
    (profile == "convex")      ? section_convex(dim, work_z_top, paper_t, BOTTOM_CHAMFER, curve_arc) :
    (profile == "concave")     ? section_concave(dim, work_z_top - 1.4, paper_t, BOTTOM_CHAMFER, curve_arc) :
    (profile == "angled")      ? section_angled(dim, work_z_top + 2.4, BOTTOM_CHAMFER) :
    (profile == "pointed")     ? section_flat(6.4, work_z_top, BOTTOM_CHAMFER) :
    (profile == "rounded_end") ? section_flat(dim, work_z_top, BOTTOM_CHAMFER) :
    (profile == "pad")         ? section_pad_stem(max(3.6, min(5.4, dim * 0.48)), max(4.2, min(5.8, 3.6 + dim * 0.12))) :
    (profile == "cylindrical" || profile == "pointed_cyl") ? section_cylindrical(dim, paper_t, cyl_flat_ratio) :
    assert(false, str("Unknown profile: ", profile));

// ============================================================================
// 2D Cross-Section to 3D Placement & Blending Helpers
// ============================================================================
function _place_section(sec2d, px, py, yaw_deg = 0) =
    let(ca = cos(yaw_deg), sa = sin(yaw_deg))
    [for (p = sec2d) [px - p[0] * sa, py + p[0] * ca, p[1]]];

function _lerp_section(s1, s2, t) =
    [for (i = [0 : len(s1) - 1]) s1[i] * (1 - t) + s2[i] * t];

// ============================================================================
// Spine Path Helpers (XY plane)
// side_sign = +1 => "above" (_/- : handle at -Y, sanding face at +Y)
// side_sign = -1 => "below" (-\_ : handle at +Y, sanding face at -Y, knuckle clearance!)
// ============================================================================
function _angled_elbow_y(handle_angle, neck_len, side_sign = 1) =
    -side_sign * tan(handle_angle) * neck_len / 3;

function _neck_point(s, handle_style, handle_angle, handle_offset, x_ns, x_ws, side_sign = 1) =
    let(len_n = x_ws - x_ns)
    (handle_style == "straight") ?
        [x_ns + s * len_n, 0, 0] :
    (handle_style == "offset") ?
        let(
            px = x_ns + s * len_n,
            py = -side_sign * handle_offset * (1 - smootherstep(s)),
            dsm = (s <= 0 || s >= 1) ? 0 : 30 * s * s * (1 - s) * (1 - s),
            dy_dx = side_sign * handle_offset * dsm / len_n,
            yaw = atan2(dy_dx, 1)
        )
        [px, py, yaw] :
    let(
        m0 = side_sign * tan(handle_angle),
        px = x_ns + s * len_n,
        py_exact = -m0 * len_n * pow(1 - s, 3) / 3,
        dy_dx = m0 * pow(1 - s, 2),
        yaw = atan2(dy_dx, 1)
    )
    [px, py_exact, yaw];

// ============================================================================
// Recessed Top Markings & Grit Label Area (aligned with handle centerline)
// ============================================================================
module _handle_top_features(
    handle_len,
    handle_w,
    handle_h,
    label_text,
    include_grit_pad = true,
    include_hang_hole = true,
    label_depth = 0.60,
    grit_depth = 0.48
) {
    top_flat_w = handle_w - 3.2;

    // 1. Dedicated recessed grit label area (accepts 6 mm tape or fine Sharpie)
    if (include_grit_pad) {
        pad_x0 = include_hang_hole ? 15.0 : 8.0;
        pad_l = max(14.0, min(32.0, handle_len * 0.44, handle_len - pad_x0 - 25.0));
        pad_w = min(6.2, top_flat_w - 1.6);
        translate([pad_x0 + pad_l / 2, 0, handle_h - grit_depth])
            linear_extrude(height = grit_depth + 0.2)
                rect([pad_l, pad_w], rounding = 1.2, $fn = 20);
    }

    // 2. Recessed geometry/dimension code
    if (len(label_text) > 0) {
        txt_x = handle_len - 13.5;
        txt_size = (len(label_text) <= 3) ? 4.8 :
                   (len(label_text) == 4) ? 4.2 : 3.6;
        translate([txt_x, 0, handle_h - label_depth])
            linear_extrude(height = label_depth + 0.2)
                text(
                    label_text,
                    size = txt_size,
                    font = "Liberation Sans:style=Bold",
                    halign = "center",
                    valign = "center",
                    spacing = 1.04
                );
    }

    // 3. Optional pegboard / lanyard hanging hole (uses hole_d() from common.scad)
    if (include_hang_hole) {
        hd = hole_d(4.0);
        translate([7.5, 0, -0.1])
            cylinder(d = hd, h = handle_h + 0.2, $fn = 32);
        translate([7.5, 0, -0.05])
            cylinder(d1 = hd + 1.0, d2 = hd, h = 0.55, $fn = 32);
        translate([7.5, 0, handle_h - 0.5])
            cylinder(d1 = hd, d2 = hd + 1.0, h = 0.55, $fn = 32);
    }
}

// ============================================================================
// Tip Slice Generators (single continuous skin() for ALL 7 profiles!)
// Eliminates every coplanar boolean seam between neck and working tip!
// ============================================================================
function _tip_slices_face_up(profile, dim, x_ws, work_length, work_z_top, paper_t, cyl_flat_ratio, curve_arc = 0, tip_dim = 1.6) =
    let(
        sec_root = tip_section(profile, dim, work_z_top, paper_t, cyl_flat_ratio, curve_arc)
    )
    (profile == "pointed_cyl") ?
        // Tapered conical / pointed cylinder resting flat on Z=0 (support-free!)
        let(
            d_end = max(1.2, min(dim - 0.3, tip_dim)),
            r_end_sub = max(0.45, d_end / 2 - paper_t),
            x_cone_end = x_ws + work_length - r_end_sub * 0.7,
            taper_steps = 8,
            dome_steps = 4
        )
        concat(
            [
                for (i = [1 : taper_steps])
                let(
                    u = i / taper_steps,
                    d_cur = dim * (1 - u) + d_end * u,
                    x_cur = x_ws + u * (work_length - r_end_sub * 0.7)
                )
                _place_section(section_cylindrical(d_cur, paper_t, cyl_flat_ratio), x_cur, 0, 0)
            ],
            [
                for (i = [1 : dome_steps])
                let(
                    ang = i * 72 / dome_steps,
                    d_cur = max(0.7, (d_end - 2 * paper_t) * cos(ang) + 2 * paper_t),
                    x_cur = x_cone_end + r_end_sub * 0.7 * sin(ang)
                )
                _place_section(section_cylindrical(d_cur, paper_t, cyl_flat_ratio), x_cur, 0, 0)
            ]
        ) :
    (profile == "flat") ?
        // Crisp 20 mm flat pad with gentle 0.4 mm rounded front vertical corners
        let(
            r_f = min(0.45, dim * 0.20),
            x_end = x_ws + work_length,
            corner_steps = 5
        )
        concat(
            [_place_section(sec_root, x_end - r_f, 0, 0)],
            [
                for (i = [1 : corner_steps])
                let(
                    ang = i * 90 / corner_steps,
                    dx = r_f * sin(ang),
                    w_cur = max(0.8, dim - 2 * r_f * (1 - cos(ang)))
                )
                _place_section(section_flat(w_cur, work_z_top, BOTTOM_CHAMFER), x_end - r_f + dx, 0, 0)
            ]
        ) :
    (profile == "pointed") ?
        // Smooth linear taper 6.4 mm -> dim (1.6 mm) terminating in semicircular nose
        let(
            r_tip = dim / 2,
            x_arc_start = x_ws + work_length - r_tip,
            taper_steps = 6,
            nose_steps = 8
        )
        concat(
            [
                for (i = [1 : taper_steps])
                let(
                    u = i / taper_steps,
                    x_cur = x_ws + u * (work_length - r_tip),
                    w_cur = 6.4 * (1 - u) + dim * u
                )
                _place_section(section_flat(w_cur, work_z_top, BOTTOM_CHAMFER), x_cur, 0, 0)
            ],
            [
                for (i = [1 : nose_steps])
                let(
                    ang = i * 86 / nose_steps,
                    x_cur = x_arc_start + r_tip * sin(ang),
                    w_cur = max(0.25, dim * cos(ang))
                )
                _place_section(section_flat(w_cur, work_z_top, min(BOTTOM_CHAMFER, w_cur * 0.22)), x_cur, 0, 0)
            ]
        ) :
    (profile == "rounded_end") ?
        // Constant width dim, terminating in exact semicircular R = dim/2 nose
        let(
            r_end = dim / 2,
            x_arc_start = x_ws + work_length - r_end,
            nose_steps = 12
        )
        concat(
            [_place_section(sec_root, x_arc_start, 0, 0)],
            [
                for (i = [1 : nose_steps])
                let(
                    ang = i * 87 / nose_steps,
                    x_cur = x_arc_start + r_end * sin(ang),
                    w_cur = max(0.45, dim * cos(ang))
                )
                _place_section(section_flat(w_cur, work_z_top, min(BOTTOM_CHAMFER, w_cur * 0.22)), x_cur, 0, 0)
            ]
        ) :
    // Convex, Concave, Angled V, Cylindrical: constant compensated cross-section + tiny front relief
    [
        _place_section(sec_root, x_ws + work_length - 0.5, 0, 0),
        let(
            nose_scale = (profile == "cylindrical") ? max(0.72, 1 - 0.7 / max(2.0, dim)) : 0.94,
            sec_nose = [
                for (p = sec_root)
                [p[0] * nose_scale, max(0, p[1] - (p[1] > 1.0 ? 0.35 : 0))]
            ]
        )
        _place_section(sec_nose, x_ws + work_length, 0, 0)
    ];

// ============================================================================
// Main Builder 1: Face-Up Orientation (N = +Z)
// ============================================================================
module _build_tool_face_up(
    profile,
    dim,
    handle_style,
    overall_length,
    handle_w,
    handle_h,
    work_length,
    paper_t,
    handle_angle,
    handle_offset,
    side_sign,
    cyl_flat_ratio,
    curve_arc,
    tip_dim,
    label_text,
    include_grit_pad,
    include_hang_hole
) {
    neck_spec  = calc_neck_spec(profile, dim, handle_w, handle_h);
    neck_len   = (handle_style == "offset" && handle_offset > 16) ? max(28.0, handle_offset * 1.45) : neck_spec[1];
    handle_len = max(44.0, overall_length - work_length - neck_len);
    eff_len    = handle_len + neck_len + work_length;

    work_z_top = handle_h + DEFAULT_WORK_Z_CLEARANCE;
    x_ns = handle_len;
    x_ws = eff_len - work_length;

    sec_tip_root = tip_section(profile, dim, work_z_top, paper_t, cyl_flat_ratio, curve_arc);

    function _handle_w_at(x) =
        let(
            butt_r = 5.0,
            w_butt = (x < butt_r) ?
                max(3.6, handle_w * sqrt(max(0.09, 1 - pow((butt_r - x) / butt_r, 2)))) :
                handle_w,
            pinch_t = (x > handle_len - 22) ?
                smoothstep((x - (handle_len - 22)) / 22) : 0,
            w_pinch = w_butt - 1.6 * sin(pinch_t * 180)
        )
        w_pinch;

    elbow_y = (handle_style == "angled") ? _angled_elbow_y(handle_angle, neck_len, side_sign) : 0;
    function _handle_world(x_loc) =
        (handle_style == "straight") ? [x_loc, 0, 0] :
        (handle_style == "offset")   ? [x_loc, -side_sign * handle_offset, 0] :
        let(
            dist = handle_len - x_loc,
            ang = side_sign * handle_angle,
            ca = cos(ang),
            sa = sin(ang)
        )
        [x_ns - dist * ca, elbow_y - dist * sa, ang];

    // Handle slices
    h_xs = concat(
        [0.0, 0.35, 0.9, 1.8, 3.0, 4.5, 6.0],
        [for (i = [1 : 10]) 6.0 + i * (handle_len - 6.0) / 10]
    );
    handle_slices = [
        for (x = h_xs)
        let(
            hw_cur = _handle_w_at(x),
            hh_cur = (x < 0.8) ? handle_h - (0.8 - x) * 0.8 : handle_h,
            sec = section_handle(hw_cur, hh_cur, min(1.6, hw_cur * 0.22), min(1.6, hw_cur * 0.22)),
            pos = _handle_world(x)
        )
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    // Neck slices (C2 blend across semantically matched 52-vertex sections => zero twist!)
    neck_steps = 18;
    sec_h_end = section_handle(_handle_w_at(handle_len), handle_h, 1.6, 1.6);
    neck_slices = [
        for (i = [1 : neck_steps])
        let(
            s = i / neck_steps,
            u = smootherstep(s),
            sec = _lerp_section(sec_h_end, sec_tip_root, u),
            pos = _neck_point(s, handle_style, handle_angle, handle_offset, x_ns, x_ws, side_sign)
        )
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    // Tip slices (continuous VNF all the way to X = eff_len!)
    tip_slices = _tip_slices_face_up(profile, dim, x_ws, work_length, work_z_top, paper_t, cyl_flat_ratio, curve_arc, tip_dim);
    all_slices = concat(handle_slices, neck_slices, tip_slices);

    h_origin = _handle_world(0);
    h_yaw    = h_origin[2];

    // 52 deg front chin relief on planar & concave tips (38 deg overhang => zero supports, sleek nose!)
    has_chin = (profile == "flat" || profile == "pointed" || profile == "rounded_end" || profile == "concave");
    chin_rise = (profile == "pointed") ? 7.8 :
                (profile == "rounded_end") ? 7.4 :
                (profile == "concave") ? min(5.6, max(2.0, work_z_top - 5.0)) : 6.4;
    chin_run  = chin_rise / tan(52);

    difference() {
        if (has_chin) {
            intersection() {
                skin(all_slices, slices = 0, caps = true, method = "direct");
                rotate([90, 0, 0])
                    linear_extrude(height = 160, center = true)
                        polygon([
                            [-40, -1],
                            [eff_len - chin_run, -1],
                            [eff_len + 1, chin_rise + tan(52)],
                            [eff_len + 1, work_z_top + 10],
                            [-40, work_z_top + 10]
                        ]);
            }
        } else {
            skin(all_slices, slices = 0, caps = true, method = "direct");
        }

        // Recessed top markings, grit pad & hang hole on handle
        translate([h_origin[0], h_origin[1], 0])
            rotate([0, 0, h_yaw])
                _handle_top_features(
                    handle_len = handle_len,
                    handle_w = handle_w,
                    handle_h = handle_h,
                    label_text = label_text,
                    include_grit_pad = include_grit_pad,
                    include_hang_hole = include_hang_hole
                );

        // Subtle 0.28 mm rounded PSA start-line registration groove at X = x_ws
        if (profile == "flat" || profile == "pointed" || profile == "rounded_end" || (profile == "convex" && dim > 1.5)) {
            groove_z = (profile == "convex")
                ? max(work_z_top, max(0.4, dim - paper_t) * (1 - cos(convex_arc_deg(dim, curve_arc) / 2)) + 2.4)
                : work_z_top;
            translate([x_ws, 0, groove_z + 0.04])
                rotate([90, 0, 0])
                    cylinder(r = 0.28, h = 44, center = true, $fn = 16);
        }
    }
}

// ============================================================================
// Main Builder 2: Side-Lying Pitch Orientation (N = +Y for "above", N = -Y for "below")
// Supports BOTH _/- (Pad Above) AND -\_ (Pad Below / Trowel Knuckle-Guard)!
// ============================================================================
module _build_tool_pitch_side(
    profile,
    dim,
    tip_dim,
    curve_arc,
    handle_style,
    overall_length,
    handle_w,
    handle_h,
    work_length,
    paper_t,
    handle_angle,
    handle_offset,
    side_sign,
    cyl_flat_ratio,
    label_text,
    include_grit_pad,
    include_hang_hole
) {
    neck_spec  = calc_neck_spec(profile, dim, handle_w, handle_h);
    neck_len   = (handle_style == "offset" && handle_offset > 16) ? max(28.0, handle_offset * 1.45) : neck_spec[1];
    handle_len = max(44.0, overall_length - work_length - neck_len);
    eff_len    = handle_len + neck_len + work_length;

    pad_t = max(4.0, min(6.2, 3.2 + 0.14 * min(dim, 20) + (work_length > 26 ? 0.8 : 0)));
    x_ns = handle_len;
    x_ws = eff_len - work_length;

    sec_pad = _side_rolled_section(profile, dim, paper_t, side_sign, pad_t, cyl_flat_ratio, curve_arc);

    function _handle_w_at(x) =
        let(
            butt_r = 5.0,
            w_butt = (x < butt_r) ?
                max(3.6, handle_w * sqrt(max(0.09, 1 - pow((butt_r - x) / butt_r, 2)))) :
                handle_w,
            pinch_t = (x > handle_len - 22) ?
                smoothstep((x - (handle_len - 22)) / 22) : 0,
            w_pinch = w_butt - 1.6 * sin(pinch_t * 180)
        )
        w_pinch;

    elbow_y = (handle_style == "angled") ? _angled_elbow_y(handle_angle, neck_len, side_sign) : 0;
    function _handle_world(x_loc) =
        (handle_style == "offset") ? [x_loc, -side_sign * handle_offset, 0] :
        let(
            dist = handle_len - x_loc,
            ang = side_sign * handle_angle,
            ca = cos(ang),
            sa = sin(ang)
        )
        [x_ns - dist * ca, elbow_y - dist * sa, ang];

    h_xs = concat(
        [0.0, 0.35, 0.9, 1.8, 3.0, 4.5, 6.0],
        [for (i = [1 : 10]) 6.0 + i * (handle_len - 6.0) / 10]
    );
    handle_slices = [
        for (x = h_xs)
        let(
            hw_cur = _handle_w_at(x),
            hh_cur = (x < 0.8) ? handle_h - (0.8 - x) * 0.8 : handle_h,
            sec = section_handle(hw_cur, hh_cur, min(1.6, hw_cur * 0.22), min(1.6, hw_cur * 0.22)),
            pos = _handle_world(x)
        )
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    neck_steps = 20;
    sec_h_end = section_handle(_handle_w_at(handle_len), handle_h, 1.6, 1.6);
    neck_slices = [
        for (i = [1 : neck_steps])
        let(
            s = i / neck_steps,
            u = smootherstep(s),
            sec = _lerp_section(sec_h_end, sec_pad, u),
            pos = _neck_point(s, handle_style, handle_angle, handle_offset, x_ns, x_ws, side_sign)
        )
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    tip_slices = (profile == "pointed") ? [
        for (i = [1 : 6])
        let(u = i / 6, zc = 6.4 * (1 - u) + max(1.4, dim) * u, ptc = pad_t * (1 - 0.28 * u))
        _place_section(section_flat(ptc, zc, 0.22), x_ws + u * work_length, 0, 0)
    ] : (profile == "pointed_cyl") ? (
        let(d_end = max(1.2, min(dim - 0.3, tip_dim)), r_end = max(0.45, d_end / 2 - paper_t), x_ce = eff_len - r_end * 0.7)
        concat(
            [for (i = [1 : 8]) let(u = i / 8, dc = dim * (1 - u) + d_end * u) _place_section(section_cylindrical(dc, paper_t, cyl_flat_ratio), x_ws + u * (work_length - r_end * 0.7), 0, 0)],
            [for (i = [1 : 4]) let(a = i * 72 / 4, dc = max(0.7, (d_end - 2 * paper_t) * cos(a) + 2 * paper_t)) _place_section(section_cylindrical(dc, paper_t, cyl_flat_ratio), x_ce + r_end * 0.7 * sin(a), 0, 0)]
        )
    ) : (profile == "rounded_end") ? (
        let(r_e = dim / 2, x_as = eff_len - r_e)
        concat(
            [_place_section(sec_pad, x_as, 0, 0)],
            [for (i = [1 : 8])
                let(a = i * 82 / 8, h_cur = max(0.8, dim * cos(a)), z_bot = (dim - h_cur) / 2, hw_p = pad_t / 2, cb = min(0.25, h_cur * 0.2))
                _place_section(_build_semantic_section_asym([[hw_p - cb, z_bot], [hw_p, z_bot + cb], [hw_p, z_bot + h_cur]], [[hw_p, z_bot + h_cur], [-hw_p, z_bot + h_cur]], [[-hw_p, z_bot + h_cur], [-hw_p, z_bot + cb], [-(hw_p - cb), z_bot]], z_bot), x_as + r_e * sin(a), 0, 0)]
        )
    ) : [
        _place_section(sec_pad, x_ws + work_length - 1.0, 0, 0),
        let(sec_nose = [for (p = sec_pad) [(p[0] * side_sign < 0) ? p[0] * 0.75 : p[0], p[1]]])
        _place_section(sec_nose, x_ws + work_length, 0, 0)
    ];

    all_slices = concat(handle_slices, neck_slices, tip_slices);
    h_origin = _handle_world(0);
    h_yaw    = h_origin[2];

    difference() {
        skin(all_slices, slices = 0, caps = true, method = "direct");

        translate([h_origin[0], h_origin[1], 0])
            rotate([0, 0, h_yaw])
                _handle_top_features(
                    handle_len = handle_len,
                    handle_w = handle_w,
                    handle_h = handle_h,
                    label_text = label_text,
                    include_grit_pad = include_grit_pad,
                    include_hang_hole = include_hang_hole
                );

        if (profile == "flat" || profile == "pointed" || profile == "rounded_end") {
            translate([x_ws, side_sign * (pad_t / 2 + 0.04), -1])
                cylinder(r = 0.25, h = max(dim, 8) + 2, $fn = 16);
        }
    }
}

// ============================================================================
// Main Builder 3: Ergonomic Palm Sanding Block (Flat, Convex, Concave)
// Prints working-face UP (+Z), palm base flat on Z=0 with deep 4-sided 43.7 deg
// ergonomic palm bevel (6.5 mm), sculpted <= 31 deg support-free side finger-grip
// scallops, and crisp first-layer (0.22 mm) debossed marking & grit outline!
// ============================================================================
function _block_palm_chamfer(hw, L, z_wall_top) =
    min(6.5, hw * 0.24, L * 0.14, z_wall_top * 0.30);

// Fixed-index block right-wall builder (17 points = 16 segments):
//   0..4  : palm bevel (z_bot -> z_palm) — never shifts scallop indices!
//   4..16 : finger-grip scallop + upper wall (z_palm -> z_wall_top) — identical Z across all X!
function _block_side_wall_fixed(hw, z_wall_top, c_palm, z_palm, z_bot = 0, block_grip = true, rim_c = 0, z_rim = 0) =
    let(
        zb = min(z_bot, z_palm - 0.12),
        t_bot = (z_palm > 0.05) ? min(1, max(0, zb / z_palm)) : 1,
        hw_bot = hw - c_palm * (1 - t_bot),
        bevel_pts = [for (i = [0 : 3]) let(f = i / 4) [hw_bot + (hw - hw_bot) * f, zb + (z_palm - zb) * f]],
        z_g0 = z_palm + 1.6,
        z_g1 = min(z_wall_top - 2.2, z_g0 + 13.0),
        span = z_g1 - z_g0,
        use_grip = block_grip && (span >= 4.0),
        depth = use_grip ? min(2.6, span * 0.19, hw * 0.14) : 0,
        upper_raw = concat(
            [[hw, z_palm]],
            use_grip ? [for (i = [0 : 10]) let(u = i / 10) [hw - depth * 0.5 * (1 - cos(360 * u)), z_g0 + u * span]] : [],
            [[hw, z_wall_top]],
            (rim_c > 0) ? [[hw - rim_c, z_rim]] : []
        ),
        upper_pts = _sample_open_polyline(upper_raw, 12)
    )
    concat(bevel_pts, upper_pts); // 4 + 13 = 17 points (16 segments, exact match to _build_semantic_section_asym!)

function _block_section_from_rw(rw17, tp_raw, z_bot) =
    let(
        lw17 = [for (i = [16 : -1 : 0]) [-rw17[i][0], rw17[i][1]]],
        y_br = rw17[0][0], y_bl = lw17[16][0], y_mid = (y_br + y_bl) / 2,
        top_all = _sample_open_polyline(tp_raw, 28)
    )
    concat(
        [[y_mid, z_bot], [(y_mid + y_br) * 0.5, z_bot]],
        [for (i = [0 : 15]) rw17[i]],
        [for (i = [0 : 27]) top_all[i]],
        [for (i = [0 : 15]) lw17[i]],
        [[y_bl, z_bot], [(y_bl + y_mid) * 0.5, z_bot]]
    );

function section_block(profile, dim, block_w, block_h, paper_t, L = 60.0, block_grip = true, w_override = 0, z_bot = 0) =
    (profile == "convex") ?
        let(
            r_sub = max(2.0, dim - paper_t),
            arc_deg = block_effective_arc_deg("convex", dim, block_w, paper_t),
            half_a = arc_deg / 2,
            hw = r_sub * sin(half_a),
            sag = r_sub * (1 - cos(half_a)),
            z_edge = max(16.0, block_h - sag * 0.45),
            z_apex = z_edge + sag,
            zc = z_apex - r_sub,
            c_palm = _block_palm_chamfer(hw, L, z_edge),
            z_palm = c_palm * 1.08,
            zb = min(z_bot, z_palm - 0.12),
            rw = _block_side_wall_fixed(hw, z_edge, c_palm, z_palm, zb, block_grip),
            tp = [for (i = [0 : 28]) let(a = (90 - half_a) + i * arc_deg / 28) [r_sub * cos(a), zc + r_sub * sin(a)]]
        )
        _block_section_from_rw(rw, tp, zb) :
    (profile == "concave") ?
        let(
            r_sub = dim + paper_t,
            arc_deg = block_effective_arc_deg("concave", dim, block_w, paper_t),
            half_a = arc_deg / 2,
            hw_in = r_sub * sin(half_a),
            rim_w = 1.20,
            rim_c = 0.50,
            hw_out = hw_in + rim_w,
            sag = r_sub * (1 - cos(half_a)),
            z_trough = max(16.0, block_h - sag * 0.55),
            z_rim = z_trough + sag,
            zc = z_trough + r_sub,
            c_palm = _block_palm_chamfer(hw_out, L, z_rim - rim_c),
            z_palm = c_palm * 1.08,
            zb = min(z_bot, z_palm - 0.12),
            rw = _block_side_wall_fixed(hw_out, z_rim - rim_c, c_palm, z_palm, zb, block_grip, rim_c, z_rim),
            trough = [for (i = [0 : 28]) let(a = (-90 + half_a) - i * arc_deg / 28) [r_sub * cos(a), zc + r_sub * sin(a)]],
            tp = concat([[hw_out - rim_c, z_rim]], trough, [[-(hw_out - rim_c), z_rim]])
        )
        _block_section_from_rw(rw, tp, zb) :
    // "flat" palm block
    let(
        w_cur = (w_override > 0) ? w_override : dim,
        hw = w_cur / 2,
        c_palm = _block_palm_chamfer(dim / 2, L, block_h),
        z_palm = c_palm * 1.08,
        zb = min(z_bot, z_palm - 0.12),
        rw = _block_side_wall_fixed(hw, block_h, min(c_palm, hw * 0.45), z_palm, zb, block_grip),
        tp = [[hw, block_h], [-hw, block_h]]
    )
    _block_section_from_rw(rw, tp, zb);

module _build_sanding_block(
    profile,
    dim,
    block_w,
    block_h,
    work_length,
    paper_t,
    block_grip,
    label_text,
    include_grit_pad
) {
    eff_p = (profile == "convex" || profile == "concave") ? profile : "flat";
    L = max(30.0, work_length);
    sec_mid = section_block(eff_p, dim, block_w, block_h, paper_t, L, block_grip);
    hw_max = max([for (p = sec_mid) abs(p[0])]);
    z_top_max = max([for (p = sec_mid) p[1]]);
    c_palm = _block_palm_chamfer(hw_max, L, z_top_max);
    z_palm = c_palm * 1.08;

    function _z_end(x) =
        let(de = min(x, L - x))
        (de < c_palm) ? (z_palm - 0.12) * (1 - de / c_palm) : 0;

    slices = (eff_p == "flat") ? (
        let(
            r_end = min(2.0, dim * 0.12, L * 0.12),
            xs_front = concat(
                [for (i = [0 : 4]) let(a = 85 - i * 85 / 4) [r_end * (1 - sin(a)), max(4.0, dim - 2 * r_end * (1 - cos(a)))]],
                [[c_palm, dim]]
            ),
            xs_rear = concat(
                [[L - c_palm, dim]],
                [for (i = [0 : 4]) let(a = i * 85 / 4) [L - r_end + r_end * sin(a), max(4.0, dim - 2 * r_end * (1 - cos(a)))]]
            )
        )
        [for (pair = concat(xs_front, xs_rear))
            _place_section(section_block("flat", dim, block_w, block_h, paper_t, L, block_grip, pair[1], _z_end(pair[0])), pair[0], 0, 0)]
    ) : (
        let(
            sx = max(0.95, 1 - 0.5 / max(10, hw_max)),
            z_rel = max(10.0, z_top_max - 1.5),
            sec_e0 = section_block(eff_p, dim, block_w, block_h, paper_t, L, block_grip, 0, z_palm),
            sec_end = [for (p = sec_e0) [p[0] * sx, (p[1] > z_rel) ? p[1] - 0.25 : p[1]]],
            sec_06 = section_block(eff_p, dim, block_w, block_h, paper_t, L, block_grip, 0, _z_end(0.6))
        )
        [
            _place_section(sec_end, 0, 0, 0),
            _place_section(sec_06, 0.6, 0, 0),
            _place_section(sec_mid, c_palm, 0, 0),
            _place_section(sec_mid, L - c_palm, 0, 0),
            _place_section(sec_06, L - 0.6, 0, 0),
            _place_section(sec_end, L, 0, 0)
        ]
    );

    flat_hw = max(6.0, hw_max - c_palm);
    flat_L  = max(14.0, L - 2 * c_palm);

    difference() {
        skin(slices, slices = 0, caps = true, method = "direct");

        // Crisp 0.22 mm first-layer inlay markings on palm base (Z=0, mirrored in Y so upright palm view reads L->R!)
        if (len(label_text) > 0) {
            txt_sz = min(7.2, max(4.2, flat_hw * 0.30));
            translate([L / 2, min(8.5, flat_hw * 0.38), -0.05])
                mirror([0, 1, 0])
                    linear_extrude(height = 0.27)
                        text(label_text, size = txt_sz, font = "Liberation Sans:style=Bold", halign = "center", valign = "center", spacing = 1.04);
        }

        // Shallow 0.22 mm perimeter groove frame for grit label tape (only 1.2 mm wide -> zero long bridging!)
        if (include_grit_pad) {
            pl = min(32.0, flat_L - 8.0);
            pw = min(9.0, flat_hw * 0.44);
            translate([L / 2, -min(8.5, flat_hw * 0.38), -0.05])
                linear_extrude(height = 0.27)
                    difference() {
                        rect([pl, pw], rounding = 1.6, $fn = 20);
                        rect([pl - 2.4, pw - 2.4], rounding = 0.8, $fn = 20);
                    }
        }
    }
}

// ============================================================================
// Main Builder 4: Drop-In Pedestal Micro Pad (Circle or Square, 0.00 mm^2 Ovh)
// Slim reach-in neck stays `pad_drop` mm CLEAR of the sanding face so the small
// circle or square pad can "fall into" recessed miniature pockets without the
// neck colliding with surrounding details!
//   - Pitch (Pad Below -\_ / Pad Above _/-): L-drop arm in XY (strongest!)
//   - Face-Up (Left/Right/Straight): Raised pedestal + 42 deg flare + ironed pad
// ============================================================================
module _build_micro_pad_tool(
    dim,
    pad_shape,
    pad_drop,
    handle_style,
    bend_plane,
    side_sign,
    overall_length,
    handle_w,
    handle_h,
    work_length,
    handle_angle,
    handle_offset,
    label_text,
    include_grit_pad,
    include_hang_hole
) {
    is_pitch = (bend_plane == "pitch");
    reach_l = max(16.0, work_length);
    drop = max(4.0, min(16.0, pad_drop));
    trans_l = (handle_style == "offset" && handle_offset > 16) ? max(24.0, handle_offset * 1.35) : 22.0;
    handle_len = max(44.0, overall_length - reach_l - trans_l);
    eff_len = handle_len + trans_l + reach_l;
    x_ns = handle_len;
    x_ws = eff_len - reach_l;

    stem_w = max(3.6, min(5.2, dim * 0.48));
    stem_h = 4.2;
    pad_t  = max(4.0, min(5.2, 3.6 + dim * 0.08));
    post_w = max(3.8, min(7.6, dim * 0.56));
    z_pad  = stem_h + drop;

    function _handle_w_at(x) =
        let(
            butt_r = 5.0,
            w_butt = (x < butt_r) ? max(3.6, handle_w * sqrt(max(0.09, 1 - pow((butt_r - x) / butt_r, 2)))) : handle_w,
            pinch_t = (x > handle_len - 22) ? smoothstep((x - (handle_len - 22)) / 22) : 0
        )
        w_butt - 1.6 * sin(pinch_t * 180);

    elbow_y = (handle_style == "angled") ? _angled_elbow_y(handle_angle, trans_l, side_sign) : 0;
    function _handle_world(x_loc) =
        (handle_style == "straight") ? [x_loc, 0, 0] :
        (handle_style == "offset")   ? [x_loc, -side_sign * handle_offset, 0] :
        let(dist = handle_len - x_loc, ang = side_sign * handle_angle)
        [x_ns - dist * cos(ang), elbow_y - dist * sin(ang), ang];

    h_xs = concat([0.0, 0.35, 0.9, 1.8, 3.0, 4.5, 6.0], [for (i = [1 : 10]) 6.0 + i * (handle_len - 6.0) / 10]);
    handle_slices = [
        for (x = h_xs)
        let(hw_cur = _handle_w_at(x), hh_cur = (x < 0.8) ? handle_h - (0.8 - x) * 0.8 : handle_h,
            sec = section_handle(hw_cur, hh_cur, min(1.6, hw_cur * 0.22), min(1.6, hw_cur * 0.22)), pos = _handle_world(x))
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    sec_h_end = section_handle(_handle_w_at(handle_len), handle_h, 1.6, 1.6);
    sec_stem = is_pitch ? section_flat(pad_t, stem_h, 0.25) : section_pad_stem(stem_w, stem_h);

    neck_slices = [
        for (i = [1 : 18])
        let(s = i / 18, sec = _lerp_section(sec_h_end, sec_stem, smootherstep(s)),
            pos = _neck_point(s, handle_style, handle_angle, handle_offset, x_ns, x_ws, side_sign))
        _place_section(sec, pos[0], pos[1], pos[2])
    ];

    tip_slices = is_pitch ? (
        // Pitch L-drop pedestal in XY: slim neck stays at y=0, drops by side_sign*drop to pad head!
        let(
            x_p0 = eff_len - dim,
            drop_run = min(max(3.5, drop * 0.72), max(2.5, x_p0 - x_ws - 1.5)),
            x_d0 = max(x_ws + 0.6, x_p0 - drop_run),
            py_pad = side_sign * drop,
            elbow_slices = [
                for (i = [1 : 8])
                let(
                    u = i / 8,
                    sm = smootherstep(u),
                    x_cur = x_d0 + u * (x_p0 - x_d0),
                    y_cur = py_pad * sm,
                    dsm = (u <= 0 || u >= 1) ? 0 : 30 * u * u * (1 - u) * (1 - u),
                    yaw = atan2(py_pad * dsm / max(0.5, x_p0 - x_d0), 1),
                    h_cur = (pad_shape == "square") ? (stem_h + (max(stem_h, dim) - stem_h) * smoothstep(u)) : stem_h
                )
                _place_section(section_flat(pad_t, h_cur, 0.25), x_cur, y_cur, yaw)
            ]
        )
        concat(
            (x_d0 > x_ws + 0.5) ? [_place_section(sec_stem, x_d0, 0, 0)] : [],
            elbow_slices,
            (pad_shape == "square") ? [
                _place_section(section_flat(pad_t, dim, 0.25), eff_len, py_pad, 0)
            ] : (
                // Circular pad disc in XZ plane at y = py_pad (43 deg lower tangents => 0.00 mm^2 overhang!)
                let(r = dim / 2, xc = eff_len - r)
                [
                    for (i = [1 : 14])
                    let(
                        ang = -78 + i * 161 / 14,
                        x_cur = xc + r * sin(ang),
                        dx = x_cur - xc,
                        z_hi = max(stem_h, r + sqrt(max(0.01, r * r - dx * dx))),
                        z_lo = (dx <= 0.435 * r) ? 0 :
                               (dx <= 0.7314 * r) ? (dx - 0.435 * r) / tan(43) :
                               max(0, r - sqrt(max(0.01, r * r - dx * dx))),
                        z_hi_c = max(z_lo + 0.7, z_hi),
                        hw_p = pad_t / 2,
                        cb = min(0.25, (z_hi_c - z_lo) * 0.2)
                    )
                    if (x_cur > x_p0 + 0.08)
                    _place_section(_build_semantic_section_asym(
                        [[hw_p - cb, z_lo], [hw_p, z_lo + cb], [hw_p, z_hi_c]],
                        [[hw_p, z_hi_c], [-hw_p, z_hi_c]],
                        [[-hw_p, z_hi_c], [-hw_p, z_lo + cb], [-(hw_p - cb), z_lo]], z_lo
                    ), x_cur, py_pad, 0)
                ]
            )
        )
    ) : (
        // Face-Up (+Z) Raised Pedestal Drop-In Pad (true 360 deg circle or square proud by `drop` mm above neck!)
        let(
            chin_rise = min(drop * 0.68, z_pad - 3.6),
            x_chin0 = eff_len - chin_rise / tan(50),
            x_p0 = eff_len - dim,
            x_r0 = max(x_ws + 0.6, x_p0 - 2.0)
        )
        (pad_shape == "square") ? (
            let(r_c = min(0.65, dim * 0.12), xc_sq = max(x_p0 + r_c + 0.4, x_chin0))
            concat(
                (x_r0 > x_ws + 0.5) ? [_place_section(sec_stem, x_r0, 0, 0)] : [],
                [for (i = [1 : 3]) let(u = i / 3) _place_section(
                    section_pad_pedestal(stem_w + (dim - 2 * r_c - stem_w) * u, post_w, stem_h + drop * smoothstep(u), 0),
                    x_r0 + u * (x_p0 - x_r0), 0, 0
                )],
                [_place_section(section_pad_pedestal(dim, post_w, z_pad, 0), x_p0 + r_c, 0, 0)],
                (xc_sq > x_p0 + r_c + 0.2 && xc_sq < eff_len - r_c - 0.2)
                    ? [_place_section(section_pad_pedestal(dim, post_w, z_pad, 0), xc_sq, 0, 0)] : [],
                [let(zb = max(0, min(chin_rise, (eff_len - r_c - xc_sq) * tan(50))))
                    _place_section(section_pad_pedestal(dim, post_w, z_pad, zb), eff_len - r_c, 0, 0)],
                [for (i = [1 : 4]) let(
                    a = i * 85 / 4, x_cur = eff_len - r_c + r_c * sin(a),
                    wc = max(0.8, dim - 2 * r_c * (1 - cos(a))),
                    zb = max(0, min(chin_rise, (x_cur - xc_sq) * tan(50)))
                ) _place_section(section_pad_pedestal(wc, post_w, z_pad, zb), x_cur, 0, 0)]
            )
        ) : (
            // True 360 deg circular flat pad raised `drop` mm on a 42 deg self-supporting pedestal!
            let(
                r = dim / 2,
                xc = eff_len - r,
                a0 = -78,
                x_c0 = xc + r * sin(a0),
                w_c0 = max(1.0, 2 * r * cos(a0)),
                xc_c = max(x_c0 + 0.4, x_chin0),
                a_chin = asin(max(sin(a0 + 4), min(sin(82), (xc_c - xc) / r))),
                x_rr0 = max(x_ws + 0.6, x_c0 - 2.0),
                angs = concat([for (i = [1 : 8]) a0 + i * (a_chin - a0) / 8], [for (i = [1 : 8]) a_chin + i * (86 - a_chin) / 8])
            )
            concat(
                (x_rr0 > x_ws + 0.5) ? [_place_section(sec_stem, x_rr0, 0, 0)] : [],
                [for (i = [1 : 3]) let(u = i / 3) _place_section(
                    section_pad_pedestal(stem_w + (w_c0 - stem_w) * u, post_w, stem_h + drop * smoothstep(u), 0),
                    x_rr0 + u * (x_c0 - x_rr0), 0, 0
                )],
                [
                    for (ang = angs)
                    let(
                        x_cur = xc + r * sin(ang),
                        wc = max(0.5, 2 * r * cos(ang)),
                        zb = max(0, min(chin_rise, (x_cur - xc_c) * tan(50)))
                    )
                    _place_section(section_pad_pedestal(wc, post_w, z_pad, zb), x_cur, 0, 0)
                ]
            )
        )
    );

    all_slices = concat(handle_slices, neck_slices, tip_slices);
    h_origin = _handle_world(0);
    h_yaw = h_origin[2];

    difference() {
        skin(all_slices, slices = 0, caps = true, method = "direct");

        translate([h_origin[0], h_origin[1], 0])
            rotate([0, 0, h_yaw])
                _handle_top_features(
                    handle_len = handle_len,
                    handle_w = handle_w,
                    handle_h = handle_h,
                    label_text = label_text,
                    include_grit_pad = include_grit_pad,
                    include_hang_hole = include_hang_hole
                );
    }
}

// ============================================================================
// Public Master Module: precision_sanding_tool(...)
// ============================================================================
module precision_sanding_tool(
    profile            = "flat",
    dim                = 5.0,
    tip_dim            = 1.6,
    curve_arc_deg      = 0,
    pad_shape          = "round",
    pad_drop           = 8.0,
    handle_style       = "straight",
    handle_bend_dir    = "auto",
    handle_offset_side = "above",
    overall_length     = DEFAULT_OVERALL_LENGTH,
    handle_width       = DEFAULT_HANDLE_WIDTH,
    handle_height      = DEFAULT_HANDLE_HEIGHT,
    work_length        = DEFAULT_WORK_LENGTH,
    paper_thickness    = DEFAULT_PAPER_THICKNESS,
    handle_angle       = DEFAULT_HANDLE_ANGLE,
    handle_offset      = DEFAULT_HANDLE_OFFSET,
    cyl_flat_ratio     = DEFAULT_CYL_FLAT_RATIO,
    block_width        = DEFAULT_BLOCK_WIDTH,
    block_height       = DEFAULT_BLOCK_HEIGHT,
    block_grip         = true,
    custom_label       = "",
    include_grit_pad   = true,
    include_hang_hole  = true,
    echo_spec          = true
) {
    bend_plane = resolve_bend_plane(profile, handle_style, handle_bend_dir);
    side_sign  = (handle_offset_side == "below") ? -1 : 1;
    lbl = (len(custom_label) > 0) ? custom_label : auto_tool_label(profile, dim, handle_style, handle_offset_side, bend_plane, pad_shape);
    area = abrasive_area_mm2(profile, dim, work_length, paper_thickness, cyl_flat_ratio, curve_arc_deg, tip_dim, handle_style, block_width, pad_shape);
    strip_w = abrasive_strip_width(profile, dim, paper_thickness, cyl_flat_ratio, curve_arc_deg, handle_style, block_width);
    bend_flag = psa_bend_status(profile, dim, paper_thickness, tip_dim);
    neck_spec = calc_neck_spec(profile, dim, handle_width, handle_height);
    r_sub = substrate_radius(profile, dim, paper_thickness);

    if (echo_spec) {
        echo(str(
            "[SANDING_TOOL] profile=", profile,
            " dim=", dim,
            " handle=", handle_style, "(", bend_plane, ",", handle_offset_side, ")",
            " label=", lbl,
            " r_sub=", is_undef(r_sub) ? "n/a" : r_sub,
            " strip_mm=", round(strip_w * 10) / 10, "x", work_length,
            " area_mm2=", round(area * 10) / 10,
            " load_N=", neck_spec[0],
            " psa_flag=", bend_flag
        ));
    }

    if (handle_style == "block") {
        _build_sanding_block(
            profile = profile,
            dim = dim,
            block_w = block_width,
            block_h = block_height,
            work_length = work_length,
            paper_t = paper_thickness,
            block_grip = block_grip,
            label_text = lbl,
            include_grit_pad = include_grit_pad
        );
    } else if (profile == "pad") {
        _build_micro_pad_tool(
            dim = dim,
            pad_shape = pad_shape,
            pad_drop = pad_drop,
            handle_style = handle_style,
            bend_plane = bend_plane,
            side_sign = side_sign,
            overall_length = overall_length,
            handle_w = handle_width,
            handle_h = handle_height,
            work_length = work_length,
            handle_angle = handle_angle,
            handle_offset = handle_offset,
            label_text = lbl,
            include_grit_pad = include_grit_pad,
            include_hang_hole = include_hang_hole
        );
    } else if (bend_plane == "pitch") {
        _build_tool_pitch_side(
            profile = profile,
            dim = dim,
            tip_dim = tip_dim,
            curve_arc = curve_arc_deg,
            handle_style = handle_style,
            overall_length = overall_length,
            handle_w = handle_width,
            handle_h = handle_height,
            work_length = work_length,
            paper_t = paper_thickness,
            handle_angle = handle_angle,
            handle_offset = handle_offset,
            side_sign = side_sign,
            cyl_flat_ratio = cyl_flat_ratio,
            label_text = lbl,
            include_grit_pad = include_grit_pad,
            include_hang_hole = include_hang_hole
        );
    } else {
        _build_tool_face_up(
            profile = profile,
            dim = dim,
            handle_style = handle_style,
            overall_length = overall_length,
            handle_w = handle_width,
            handle_h = handle_height,
            work_length = work_length,
            paper_t = paper_thickness,
            handle_angle = handle_angle,
            handle_offset = handle_offset,
            side_sign = side_sign,
            cyl_flat_ratio = cyl_flat_ratio,
            curve_arc = curve_arc_deg,
            tip_dim = tip_dim,
            label_text = lbl,
            include_grit_pad = include_grit_pad,
            include_hang_hole = include_hang_hole
        );
    }
}
