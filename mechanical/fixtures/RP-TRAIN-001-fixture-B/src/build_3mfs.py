"""
Generate genuine OrcaSlicer 2.5.4 project 3MF files for Concept B fixture (Bambu Lab P1S 0.4 mm, PETG).
- 8 per-part 3MFs (on-bed orientation, embedded P1S + PETG settings, sliced + verified)
- 3 print-plate 3MFs on 256x256 bed (default 20% gyroid + per-object 40% gyroid overrides for turntable/uprights/clamp/jaws + brim on small/narrow parts), re-sliced after override injection
- 1 assembled-view 3MF (35 deg tilt, separate named objects)
"""
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import fixture_B as F
import assembly as A

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "step")
OUT_3MF = os.path.join(HERE, "..", "3mf")
ORCA = "/workspace/rackpower-rp-train-001/fixture/.slicers/squashfs-root/AppRun"
WORK = "/tmp/orca_concept_b"

os.makedirs(OUT_3MF, exist_ok=True)
os.makedirs(WORK, exist_ok=True)

MACHINE_CFG = {
    "type": "machine",
    "name": "Bambu Lab P1S 0.4 nozzle",
    "from": "user",
    "printer_model": "Bambu Lab P1S",
    "printer_variant": "0.4",
    "printer_settings_id": "Bambu Lab P1S 0.4 nozzle",
    "nozzle_diameter": ["0.4"],
    "printable_area": ["0x0", "256x0", "256x256", "0x256"],
    "printable_height": "256",
    "bed_exclude_area": ["0x0", "18x0", "18x28", "0x28"],
    "gcode_flavor": "marlin",
    "extruder_clearance_height_to_lid": "140",
    "extruder_clearance_height_to_rod": "36",
    "extruder_clearance_radius": "57",
    "machine_max_acceleration_x": ["20000", "20000"],
    "machine_max_acceleration_y": ["20000", "20000"],
    "machine_max_acceleration_z": ["500", "500"],
    "machine_max_acceleration_e": ["5000", "5000"],
    "machine_max_acceleration_extruding": ["20000", "20000"],
    "machine_max_acceleration_retracting": ["5000", "5000"],
    "machine_max_acceleration_travel": ["20000", "20000"],
    "machine_max_speed_x": ["500", "500"],
    "machine_max_speed_y": ["500", "500"],
    "machine_max_speed_z": ["20", "20"],
    "machine_max_speed_e": ["30", "30"],
    "machine_max_jerk_x": ["9", "9"],
    "machine_max_jerk_y": ["9", "9"],
}

FILAMENT_CFG = {
    "type": "filament",
    "name": "Generic PETG",
    "from": "user",
    "filament_settings_id": ["Generic PETG"],
    "filament_type": ["PETG"],
    "filament_density": ["1.27"],
    "filament_diameter": ["1.75"],
    "nozzle_temperature": ["255"],
    "nozzle_temperature_initial_layer": ["255"],
    "textured_plate_temp": ["70"],
    "textured_plate_temp_initial_layer": ["70"],
    "hot_plate_temp": ["70"],
    "hot_plate_temp_initial_layer": ["70"],
    "eng_plate_temp": ["70"],
    "eng_plate_temp_initial_layer": ["70"],
    "cool_plate_temp": ["70"],
    "cool_plate_temp_initial_layer": ["70"],
    "filament_max_volumetric_speed": ["12"],
    "fan_min_speed": ["10"],
    "fan_max_speed": ["40"],
    "close_fan_the_first_x_layers": ["3"],
}

def make_process_cfg(infill="20%", brim="no_brim", brim_width="5"):
    return {
        "type": "process",
        "name": "0.20mm Standard @BBL X1C",
        "from": "user",
        "print_settings_id": "0.20mm Standard @BBL X1C",
        "layer_height": "0.2",
        "initial_layer_print_height": "0.2",
        "wall_loops": "3",
        "top_shell_layers": "5",
        "bottom_shell_layers": "4",
        "sparse_infill_density": infill,
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
        "brim_type": brim,
        "brim_width": brim_width,
        "outer_wall_speed": "200",
        "inner_wall_speed": "300",
        "sparse_infill_speed": "270",
        "default_acceleration": "10000",
        "travel_speed": "500",
    }

MACHINE_PATH = os.path.join(WORK, "machine.json")
FILAMENT_PATH = os.path.join(WORK, "filament.json")
json.dump(MACHINE_CFG, open(MACHINE_PATH, "w"), indent=2)
json.dump(FILAMENT_CFG, open(FILAMENT_PATH, "w"), indent=2)

PROC_PATHS = {}
for key, cfg in [
    ("20_nobrim", make_process_cfg("20%", "no_brim")),
    ("20_brim4",  make_process_cfg("20%", "outer_only", "4")),
    ("40_nobrim", make_process_cfg("40%", "no_brim")),
    ("40_brim5",  make_process_cfg("40%", "outer_only", "5")),
]:
    p = os.path.join(WORK, f"proc_{key}.json")
    json.dump(cfg, open(p, "w"), indent=2)
    PROC_PATHS[key] = p


def run_orca(args, outdir):
    os.makedirs(outdir, exist_ok=True)
    cmd = ["xvfb-run", "-a", ORCA] + args + ["--outputdir", outdir]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("ORCA ERROR:", r.returncode, r.stdout[-800:], r.stderr[-800:])
        raise RuntimeError(f"Orca failed: {cmd}")
    return r


def patch_3mf_metadata(path_3mf, title, description, per_obj_overrides=None):
    """Ensure Core 3MF metadata (Title, Designer, Description) and optional per-object overrides in model_settings.config."""
    tmp = path_3mf + ".tmp"
    with zipfile.ZipFile(path_3mf, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "3D/3dmodel.model":
                txt = data.decode("utf-8")
                # Replace empty metadata tags or insert if missing
                def set_meta(s, name, val):
                    tag_empty = f'<metadata name="{name}"></metadata>'
                    tag_self = f'<metadata name="{name}"/>'
                    repl = f'<metadata name="{name}">{val}</metadata>'
                    if tag_empty in s:
                        return s.replace(tag_empty, repl, 1)
                    if tag_self in s:
                        return s.replace(tag_self, repl, 1)
                    if f'<metadata name="{name}">' in s:
                        import re
                        return re.sub(rf'<metadata name="{name}">.*?</metadata>', repl, s, count=1, flags=re.S)
                    return s.replace("</metadata>\n", f"</metadata>\n {repl}\n", 1)
                txt = set_meta(txt, "Title", title)
                txt = set_meta(txt, "Designer", "RackPower Labs")
                txt = set_meta(txt, "Description", description)
                data = txt.encode("utf-8")
            elif item.filename == "Metadata/model_settings.config" and per_obj_overrides:
                root = ET.fromstring(data)
                for obj in root.findall("object"):
                    name_el = None
                    for m in obj.findall("metadata"):
                        if m.get("key") == "name":
                            name_el = m.get("value", "")
                    if not name_el:
                        continue
                    for match_substr, kv in per_obj_overrides.items():
                        if match_substr in name_el:
                            for k, v in kv.items():
                                # remove existing if present
                                for existing in list(obj.findall("metadata")):
                                    if existing.get("key") == k:
                                        obj.remove(existing)
                                el = ET.Element("metadata", {"key": k, "value": str(v)})
                                obj.insert(2, el)
                data = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8")
            zout.writestr(item, data)
    os.replace(tmp, path_3mf)


def parse_stats(outdir):
    sp = os.path.join(outdir, "plate_1.statistics.json")
    d = json.load(open(sp))
    s = d["summary"]
    return {
        "time_s": round(s["time"], 1),
        "time_min": round(s["time"] / 60.0, 1),
        "weight_g": round(s["weight"], 2),
        "layers": int(s["layer_count"]),
        "support_g": round(s["filaments"][0]["support"]["weight"], 2),
    }


def check_gcode_settings(outdir):
    gp = os.path.join(outdir, "plate_1.gcode")
    found = {}
    want = ("layer_height", "wall_loops", "sparse_infill_density", "sparse_infill_pattern",
            "enable_support", "brim_type", "printer_model", "filament_type",
            "nozzle_temperature", "textured_plate_temp")
    with open(gp) as f:
        for line in f:
            if line.startswith("; "):
                for k in want:
                    pref = f"; {k} = "
                    if line.startswith(pref):
                        found[k] = line[len(pref):].strip()
    return found


# ============================== 1. PER-PART 3MFs ==============================
PART_SPECS = [
    ("base",       "20_nobrim", "RP-TRAIN-001 Concept B - Base (20% gyroid, PETG)"),
    ("turntable",  "40_nobrim", "RP-TRAIN-001 Concept B - Turntable (40% gyroid, PETG)"),
    ("upright",    "40_nobrim", "RP-TRAIN-001 Concept B - Upright x2 (40% gyroid, PETG)"),
    ("clamp",      "40_nobrim", "RP-TRAIN-001 Concept B - Tilting Clamp Frame (40% gyroid, PETG)"),
    ("jaw_left",   "40_brim5",  "RP-TRAIN-001 Concept B - Left Sliding Jaw (40% gyroid, 5mm brim, PETG)"),
    ("jaw_right",  "40_brim5",  "RP-TRAIN-001 Concept B - Right Sliding Jaw (40% gyroid, 5mm brim, PETG)"),
    ("ring",       "20_nobrim", "RP-TRAIN-001 Concept B - Drop-On Stencil Ring (20% gyroid, PETG)"),
    ("thumb_knob", "20_brim4",  "RP-TRAIN-001 Concept B - M3 Thumb Knob x4 (20% gyroid, 4mm brim, PETG)"),
]

report = {"parts": {}, "plates": {}}
print("=== 1. SLICING & EXPORTING 8 PER-PART 3MFs ===")
for name, proc_key, desc in PART_SPECS:
    od = os.path.join(WORK, f"part_{name}")
    shutil.rmtree(od, ignore_errors=True)
    stl = os.path.join(BUILD, f"{name}.stl")
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS[proc_key]}",
        "--load-filaments", FILAMENT_PATH,
        "--arrange", "1",
        "--slice", "0",
        "--export-statistics",
        "--export-3mf", f"{name}.3mf",
        stl,
    ], od)
    dst = os.path.join(OUT_3MF, f"{name}.3mf")
    shutil.copy2(os.path.join(od, f"{name}.3mf"), dst)
    patch_3mf_metadata(dst, f"RP-TRAIN-001 Fixture B - {name}", desc)
    st = parse_stats(od)
    gc = check_gcode_settings(od)
    report["parts"][name] = {"stats": st, "gcode": gc, "proc": proc_key}
    print(f"  {name:12s} {st['time_min']:5.1f} min | {st['weight_g']:6.2f} g | layers={st['layers']:3d} | "
          f"infill={gc.get('sparse_infill_density')} walls={gc.get('wall_loops')} sup={gc.get('enable_support')} brim={gc.get('brim_type')}")

# ============================== 2. PRINT PLATES (256x256 P1S) ==============================
# Create duplicate STL copies with distinct filenames for multi-copy objects so Orca names each cleanly
def copy_stl(src_name, dst_name):
    p = os.path.join(WORK, f"{dst_name}.stl")
    shutil.copy2(os.path.join(BUILD, f"{src_name}.stl"), p)
    return p

PLATES = [
    (
        "plate_1_base_and_knobs",
        "RP-TRAIN-001 Concept B - Plate 1: Base + 4x Thumb Knobs (P1S, PETG)",
        [
            copy_stl("base", "base"),
            copy_stl("thumb_knob", "thumb_knob_1"),
            copy_stl("thumb_knob", "thumb_knob_2"),
            copy_stl("thumb_knob", "thumb_knob_3"),
            copy_stl("thumb_knob", "thumb_knob_4"),
        ],
        {
            "thumb_knob": {"brim_type": "outer_only", "brim_width": "4"},
        },
    ),
    (
        "plate_2_turntable_and_ring",
        "RP-TRAIN-001 Concept B - Plate 2: Turntable (40%) + Stencil Ring (20%) (P1S, PETG)",
        [
            copy_stl("turntable", "turntable"),
            copy_stl("ring", "ring"),
        ],
        {
            "turntable": {"sparse_infill_density": "40%"},
        },
    ),
    (
        "plate_3_clamp_uprights_jaws",
        "RP-TRAIN-001 Concept B - Plate 3: Clamp + 2x Uprights + Jaws L/R (40%, brim on jaws) (P1S, PETG)",
        [
            copy_stl("clamp", "clamp"),
            copy_stl("upright", "upright_1"),
            copy_stl("upright", "upright_2"),
            copy_stl("jaw_left", "jaw_left"),
            copy_stl("jaw_right", "jaw_right"),
        ],
        {
            "clamp": {"sparse_infill_density": "40%"},
            "upright": {"sparse_infill_density": "40%"},
            "jaw_left": {"sparse_infill_density": "40%", "brim_type": "outer_only", "brim_width": "5"},
            "jaw_right": {"sparse_infill_density": "40%", "brim_type": "outer_only", "brim_width": "5"},
        },
    ),
]

print("\n=== 2. BUILDING & RE-SLICING 3 PRINT PLATES (WITH PER-OBJECT 40% OVERRIDES) ===")
for pname, desc, stls, overrides in PLATES:
    od1 = os.path.join(WORK, f"{pname}_pass1")
    od2 = os.path.join(WORK, f"{pname}_pass2")
    shutil.rmtree(od1, ignore_errors=True)
    shutil.rmtree(od2, ignore_errors=True)
    # Pass 1: arrange on 256x256 bed with 20% default & export 3MF
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['20_nobrim']}",
        "--load-filaments", FILAMENT_PATH,
        "--arrange", "1",
        "--slice", "0",
        "--export-statistics",
        "--export-3mf", f"{pname}.3mf",
    ] + stls, od1)
    st1 = parse_stats(od1)
    p1_3mf = os.path.join(od1, f"{pname}.3mf")
    # Inject per-object overrides + Core metadata
    patch_3mf_metadata(p1_3mf, f"RP-TRAIN-001 Fixture B - {pname}", desc, per_obj_overrides=overrides)
    # Pass 2: re-slice the patched 3MF directly (without --load-settings so embedded project + object settings are tested!)
    run_orca([
        "--slice", "0",
        "--export-statistics",
        "--export-3mf", f"{pname}.3mf",
        p1_3mf,
    ], od2)
    st2 = parse_stats(od2)
    gc2 = check_gcode_settings(od2)
    dst = os.path.join(OUT_3MF, f"{pname}.3mf")
    shutil.copy2(os.path.join(od2, f"{pname}.3mf"), dst)
    # Re-ensure Core metadata survived pass 2
    patch_3mf_metadata(dst, f"RP-TRAIN-001 Fixture B - {pname}", desc)
    # Verify model_settings.config still carries per-object overrides
    with zipfile.ZipFile(dst) as zf:
        ms = zf.read("Metadata/model_settings.config").decode("utf-8")
        has_40 = 'sparse_infill_density" value="40%"' in ms
    report["plates"][pname] = {"pass1_20pct": st1, "pass2_overrides": st2, "gcode": gc2, "has_40_override": has_40}
    print(f"  {pname:28s} 20%={st1['weight_g']:6.2f}g -> w/overrides={st2['weight_g']:6.2f}g "
          f"(+{st2['weight_g']-st1['weight_g']:.2f}g) | {st2['time_min']:5.1f} min | has_40_xml={has_40}")

# ============================== 3. ASSEMBLED VIEW 3MF (35 DEG) ==============================
print("\n=== 3. EXPORTING ASSEMBLED VIEW 3MF (35 DEG, SEPARATE OBJECTS) ===")
asm_dir = os.path.join(WORK, "assembled_stls")
shutil.rmtree(asm_dir, ignore_errors=True)
os.makedirs(asm_dir, exist_ok=True)
P35 = A.assembled(tilt_deg=35.0, stencil=False, jaw_open=0.0, include_board=True)
asm_stls = []
for n, s in P35.items():
    p = os.path.join(asm_dir, f"{n}.stl")
    cq.exporters.export(s, p, tolerance=0.05)
    asm_stls.append(p)
od_asm = os.path.join(WORK, "assembled_out")
shutil.rmtree(od_asm, ignore_errors=True)
run_orca([
    "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['20_nobrim']}",
    "--load-filaments", FILAMENT_PATH,
    "--arrange", "0",
    "--export-3mf", "assembled_35deg.3mf",
] + asm_stls, od_asm)
dst_asm = os.path.join(OUT_3MF, "assembled_35deg.3mf")
shutil.copy2(os.path.join(od_asm, "assembled_35deg.3mf"), dst_asm)
patch_3mf_metadata(dst_asm, "RP-TRAIN-001 Fixture B - Assembled View (35 deg)",
                   "Assembled reference view at 35 deg tilt (separate objects, not for printing).")
print("  Wrote:", dst_asm, f"({os.path.getsize(dst_asm)//1024} KB)")

json.dump(report, open(os.path.join(OUT_3MF, "slice_report.json"), "w"), indent=2)
print("DONE. Saved slice_report.json")
