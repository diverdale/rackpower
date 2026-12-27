"""
Round 3 OrcaSlicer 2.5.4 P1S + AMS project 3MF builder for Quick-Lock Printed PCB Fixture.
- Separately printed FACE-DOWN multi-color AMS branding insert (White PETG on layers 1-3 only!).
- Single-color Charcoal PETG rail bodies (0 AMS swaps on the rail itself!).
- Removable snap-fit printed end stops (2x per kit).
- Compact mechanical fit-test coupon plate (plate_fit_test_coupon.3mf), Round 3: SINGLE-COLOR Charcoal PETG (25_single, prime tower off, all parts extruder 1 -> 0 AMS swaps).
- Single-plate P1S kits for 100 / 150 / 200 mm variants (150 mm = preferred first prototype).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cadquery as cq
import quick_lock_cad as Q

BUILD = Q.OUT
OUT_3MF = os.path.join(HERE, "3mf")
OUT_PARTS = os.path.join(OUT_3MF, "parts")
OUT_PLATES = os.path.join(OUT_3MF, "plates")
ORCA = "/workspace/rackpower-rp-train-001/fixture/.slicers/squashfs-root/AppRun"
WORK = "/tmp/orca_quick_lock_r3"

shutil.rmtree(WORK, ignore_errors=True)
shutil.rmtree(OUT_PARTS, ignore_errors=True)
shutil.rmtree(OUT_PLATES, ignore_errors=True)
for d in (OUT_3MF, OUT_PARTS, OUT_PLATES, WORK):
    os.makedirs(d, exist_ok=True)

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
    "single_extruder_multi_material": "1",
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

def make_fil_cfg(name, color):
    return {
        "type": "filament",
        "name": name,
        "from": "user",
        "filament_settings_id": [name],
        "filament_type": ["PETG"],
        "filament_colour": [color],
        "filament_density": ["1.27"],
        "filament_diameter": ["1.75"],
        "nozzle_temperature": ["255"],
        "nozzle_temperature_initial_layer": ["255"],
        "nozzle_temperature_range_low": ["220"],
        "nozzle_temperature_range_high": ["270"],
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

def make_proc_cfg(infill="25%", brim="no_brim", brim_width="4", prime_tower="1"):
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
        "enable_prime_tower": prime_tower,
        "prime_tower_width": "25",
        "brim_type": brim,
        "brim_width": brim_width,
        "outer_wall_speed": "200",
        "inner_wall_speed": "300",
        "sparse_infill_speed": "270",
        "default_acceleration": "10000",
        "travel_speed": "500",
    }

MACHINE_PATH = os.path.join(WORK, "machine.json")
json.dump(MACHINE_CFG, open(MACHINE_PATH, "w"), indent=2)

FIL_PATHS = []
for idx, (fname, fcol) in enumerate([
    ("Generic PETG - Charcoal", "#2B2E34"),
    ("Generic PETG - White", "#F5F6F8"),
    ("Generic PETG - Safety Orange", "#FF6A1A"),
], start=1):
    p = os.path.join(WORK, f"fil_{idx}.json")
    json.dump(make_fil_cfg(fname, fcol), open(p, "w"), indent=2)
    FIL_PATHS.append(p)
FIL_ARG = ";".join(FIL_PATHS)

PROC_PATHS = {}
for k, cfg in [
    ("25_ams",    make_proc_cfg("25%", "no_brim", "4", "1")),
    ("25_single", make_proc_cfg("25%", "no_brim", "4", "0")),
    ("40_single", make_proc_cfg("40%", "no_brim", "4", "0")),
    ("40_brim4",  make_proc_cfg("40%", "outer_only", "4", "0")),
]:
    p = os.path.join(WORK, f"proc_{k}.json")
    json.dump(cfg, open(p, "w"), indent=2)
    PROC_PATHS[k] = p


def make_multipart_3mf(path_3mf, obj_name, parts_list):
    objs_xml, comps_xml, parts_meta = [], [], []
    next_id = 1
    for pname, stl_path, ext in parts_list:
        m = trimesh.load(stl_path, force="mesh")
        verts = "\n".join(f'          <vertex x="{v[0]:.5f}" y="{v[1]:.5f}" z="{v[2]:.5f}"/>' for v in m.vertices)
        tris = "\n".join(f'          <triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}"/>' for f in m.faces)
        oid = next_id
        next_id += 1
        objs_xml.append(f'''    <object id="{oid}" type="model">
      <mesh>
        <vertices>
{verts}
        </vertices>
        <triangles>
{tris}
        </triangles>
      </mesh>
    </object>''')
        comps_xml.append(f'        <component objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
        parts_meta.append(f'''    <part id="{oid}" subtype="normal_part">
      <metadata key="name" value="{pname}"/>
      <metadata key="extruder" value="{ext}"/>
    </part>''')
    parent_id = next_id
    model_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <resources>
{chr(10).join(objs_xml)}
    <object id="{parent_id}" type="model">
      <components>
{chr(10).join(comps_xml)}
      </components>
    </object>
  </resources>
  <build>
    <item objectid="{parent_id}" transform="1 0 0 0 1 0 0 0 1 128 128 0"/>
  </build>
</model>'''
    ms_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="{parent_id}">
    <metadata key="name" value="{obj_name}"/>
    <metadata key="extruder" value="1"/>
{chr(10).join(parts_meta)}
  </object>
</config>'''
    rels = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>'
    ctypes = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="text/xml"/>
</Types>'''
    with zipfile.ZipFile(path_3mf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", ctypes)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)
        zf.writestr("Metadata/model_settings.config", ms_xml)


def run_orca(args, outdir):
    os.makedirs(outdir, exist_ok=True)
    cmd = ["xvfb-run", "-a", ORCA] + args + ["--outputdir", outdir]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("ORCA ERROR:", r.returncode, r.stdout[-800:], r.stderr[-800:])
        raise RuntimeError(f"Orca failed: {cmd}")
    return r


def patch_3mf(path_3mf, title, description, per_obj_overrides=None):
    tmp = path_3mf + ".tmp"
    with zipfile.ZipFile(path_3mf, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "3D/3dmodel.model":
                txt = data.decode("utf-8")
                def set_meta(s, name, val):
                    repl = f'<metadata name="{name}">{val}</metadata>'
                    if f'<metadata name="{name}"></metadata>' in s:
                        return s.replace(f'<metadata name="{name}"></metadata>', repl, 1)
                    if f'<metadata name="{name}"/>' in s:
                        return s.replace(f'<metadata name="{name}"/>', repl, 1)
                    if f'<metadata name="{name}">' in s:
                        return re.sub(rf'<metadata name="{name}">.*?</metadata>', repl, s, count=1, flags=re.S)
                    return s.replace("</metadata>\n", f"</metadata>\n {repl}\n", 1)
                txt = set_meta(txt, "Title", title)
                txt = set_meta(txt, "Designer", "RackPower Labs")
                txt = set_meta(txt, "Description", description)
                data = txt.encode("utf-8")
            elif item.filename == "Metadata/model_settings.config" and per_obj_overrides:
                root = ET.fromstring(data)
                for obj in root.findall("object"):
                    oname = ""
                    for m in obj.findall("metadata"):
                        if m.get("key") == "name":
                            oname = m.get("value", "")
                    for substr, kv in per_obj_overrides.items():
                        if substr in oname:
                            for k, v in kv.items():
                                for m in list(obj.findall("metadata")):
                                    if m.get("key") == k:
                                        obj.remove(m)
                                el = ET.SubElement(obj, "metadata")
                                el.set("key", k)
                                el.set("value", str(v))
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            zout.writestr(item, data)
    os.replace(tmp, path_3mf)


def parse_slice_stats(outdir):
    sfiles = sorted(f for f in os.listdir(outdir) if f.endswith(".statistics.json"))
    res = {"plates": len(sfiles), "time_min": 0.0, "total_g": 0.0, "per_slot_g": [0.0, 0.0, 0.0], "prime_tower_g": 0.0, "support_g": 0.0, "layers": 0, "ams_swaps": 0}
    for sf in sfiles:
        s = json.load(open(os.path.join(outdir, sf)))["summary"]
        res["time_min"] += float(s.get("time", 0.0)) / 60.0
        res["total_g"] += float(s.get("weight", 0.0))
        res["layers"] += int(s.get("layer_count", 0))
        res["ams_swaps"] += int(s.get("filament_changes", 0))
        for f in s.get("filaments", []):
            idx = int(f["id"]) - 1
            if 0 <= idx < 3:
                res["per_slot_g"][idx] = round(res["per_slot_g"][idx] + float(f.get("weight", 0.0)), 2)
            res["prime_tower_g"] += float(f.get("prime_tower", {}).get("weight", 0.0))
            res["support_g"] += float(f.get("support", {}).get("weight", 0.0))
    res["time_min"] = round(res["time_min"], 1)
    res["total_g"] = round(res["total_g"], 2)
    res["prime_tower_g"] = round(res["prime_tower_g"], 2)
    res["support_g"] = round(res["support_g"], 2)
    return res


report = {"parts": {}, "plates": {}}

# ============================== 1. PER-PART 3MFs ==============================
print("=== 1. EXPORTING PER-PART 3MFs (3 RAILS + 3 FACE-DOWN AMS INSERTS + 9 SHARED/COUPON PARTS) ===")
INSERT_INPUT_3MFS = {}
for span in Q.RAIL_VARIANTS:
    sp = Q.rail_specs(span)
    # 1a. Single-color Charcoal PETG rail (0 AMS swaps!)
    od_r = os.path.join(WORK, f"part_rail_{span}mm")
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['25_single']}",
        "--load-filaments", FIL_ARG,
        "--arrange", "1", "--slice", "0", "--export-statistics",
        "--export-3mf", f"rail_{span}mm.3mf",
        os.path.join(BUILD, f"rail_{span}mm.stl"),
    ], od_r)
    dst_r = os.path.join(OUT_PARTS, f"rail_{span}mm.3mf")
    shutil.copy2(os.path.join(od_r, f"rail_{span}mm.3mf"), dst_r)
    patch_3mf(dst_r, f"Quick-Lock R3 - {span}mm Rail",
              f"Open-ended {span}mm span ({sp['overall_mm']:.0f}mm overall) dovetail rail with end-stop pockets & front branding pocket.")
    st_r = parse_slice_stats(od_r)
    report["parts"][f"rail_{span}mm"] = st_r
    print(f"  rail_{span}mm            : {st_r['time_min']:5.1f} min | {st_r['total_g']:6.2f} g | swaps={st_r['ams_swaps']} | sup={st_r['support_g']}")

    # 1b. Face-down multi-part AMS branding insert (White on layers 1-3 only!)
    in_ins = os.path.join(WORK, f"branding_insert_{span}mm_in.3mf")
    make_multipart_3mf(in_ins, f"branding_insert_{span}mm", [
        (f"branding_insert_{span}mm_body", os.path.join(BUILD, f"branding_insert_{span}mm_body.stl"), 1),
        (f"branding_insert_{span}mm_logo", os.path.join(BUILD, f"branding_insert_{span}mm_logo.stl"), 2),
    ])
    INSERT_INPUT_3MFS[span] = in_ins
    od_i = os.path.join(WORK, f"part_insert_{span}mm")
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['25_ams']}",
        "--load-filaments", FIL_ARG,
        "--arrange", "1", "--slice", "0", "--export-statistics",
        "--export-3mf", f"branding_insert_{span}mm.3mf",
        in_ins,
    ], od_i)
    dst_i = os.path.join(OUT_PARTS, f"branding_insert_{span}mm.3mf")
    shutil.copy2(os.path.join(od_i, f"branding_insert_{span}mm.3mf"), dst_i)
    patch_3mf(dst_i, f"Quick-Lock R3 - {span}mm Face-Down Branding Insert",
              f"Face-down 2-color AMS RACKPOWER LABS insert (3 layers white inlay) for {span}mm rail.")
    st_i = parse_slice_stats(od_i)
    report["parts"][f"branding_insert_{span}mm"] = st_i
    print(f"  branding_insert_{span}mm : {st_i['time_min']:5.1f} min | {st_i['total_g']:6.2f} g {st_i['per_slot_g']} | swaps={st_i['ams_swaps']}")

SHARED_PARTS = [
    ("end_stop",        "40_single", 1, "Removable Positively-Retained Printed End Stop (40% gyroid, Charcoal PETG)"),
    ("tower",           "25_single", 1, "Sliding Tower (25% gyroid, Charcoal PETG)"),
    ("jaw",             "40_single", 1, "360-deg Rotating V-Groove Jaw with Compliant S-Flexure (40% gyroid, Charcoal PETG)"),
    ("cam_lever",       "40_single", 3, "Positive-Retraction Cam-Lock Lever (40% gyroid, Safety Orange PETG)"),
    ("pawl",            "40_single", 3, "Positive-Retraction Toothed Locking Pawl (40% gyroid, Safety Orange PETG)"),
    ("pivot_pin",       "40_brim4",  1, "Flat-Bottom Snap-Fit Pivot Pin (40% gyroid, 4mm brim, Charcoal PETG)"),
    ("thumb_nut",       "40_single", 3, "Knurled M14x2.5 Tilt-Lock Thumb-Nut (40% gyroid, Safety Orange PETG)"),
    ("fit_test_base",   "25_single", 1, "Fit-Test Coupon Base: 40mm Dovetail Stub + End-Stop Pocket + M14x2.5 Thread Post"),
    ("fit_test_saddle", "25_single", 1, "Fit-Test Coupon Saddle: Lower Tower Dovetail + Cam/Pawl Bay"),
]
for name, proc_key, ext, desc in SHARED_PARTS:
    od1 = os.path.join(WORK, f"part_{name}_p1")
    od2 = os.path.join(WORK, f"part_{name}_p2")
    stl = os.path.join(BUILD, f"{name}.stl")
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS[proc_key]}",
        "--load-filaments", FIL_ARG,
        "--arrange", "1", "--slice", "0",
        "--export-3mf", f"{name}.3mf",
        stl,
    ], od1)
    p1 = os.path.join(od1, f"{name}.3mf")
    patch_3mf(p1, f"Quick-Lock R3 - {name}", desc, per_obj_overrides={name: {"extruder": str(ext)}})
    run_orca(["--slice", "0", "--export-statistics", "--export-3mf", f"{name}.3mf", p1], od2)
    dst = os.path.join(OUT_PARTS, f"{name}.3mf")
    shutil.copy2(os.path.join(od2, f"{name}.3mf"), dst)
    patch_3mf(dst, f"Quick-Lock R3 - {name}", desc)
    st = parse_slice_stats(od2)
    report["parts"][name] = st
    print(f"  {name:20s}: {st['time_min']:5.1f} min | {st['total_g']:6.2f} g {st['per_slot_g']} | sup={st['support_g']}")

# ============================== 2. SINGLE-PLATE P1S + AMS KITS + FIT-TEST COUPON ==============================
print("\n=== 2. BUILDING & SLICING 3 SINGLE-PLATE KITS + FIT-TEST COUPON PLATE ===")
def dup_stl(src, dst_stem):
    p = os.path.join(WORK, f"{dst_stem}.stl")
    shutil.copy2(os.path.join(BUILD, f"{src}.stl"), p)
    return p

CARRIAGE_AND_STOPS_STLS = [
    dup_stl("end_stop",  "end_stop_1"),
    dup_stl("end_stop",  "end_stop_2"),
    dup_stl("tower",     "tower_1"),
    dup_stl("tower",     "tower_2"),
    dup_stl("jaw",       "jaw_1"),
    dup_stl("jaw",       "jaw_2"),
    dup_stl("cam_lever", "cam_lever_1"),
    dup_stl("cam_lever", "cam_lever_2"),
    dup_stl("pawl",      "pawl_1"),
    dup_stl("pawl",      "pawl_2"),
    dup_stl("pivot_pin", "pivot_pin_1"),
    dup_stl("pivot_pin", "pivot_pin_2"),
    dup_stl("thumb_nut", "thumb_nut_1"),
    dup_stl("thumb_nut", "thumb_nut_2"),
]

PLATE_OVERRIDES = {
    "rail_":           {"sparse_infill_density": "25%", "extruder": "1"},
    "end_stop":        {"sparse_infill_density": "40%", "extruder": "1"},
    "tower":           {"sparse_infill_density": "25%", "extruder": "1"},
    "jaw":             {"sparse_infill_density": "40%", "extruder": "1"},
    "pivot_pin":       {"sparse_infill_density": "40%", "extruder": "1", "brim_type": "outer_only", "brim_width": "4"},
    "cam_lever":       {"sparse_infill_density": "40%", "extruder": "3"},
    "pawl":            {"sparse_infill_density": "40%", "extruder": "3"},
    "thumb_nut":       {"sparse_infill_density": "40%", "extruder": "3"},
    "fit_test_base":   {"sparse_infill_density": "25%", "extruder": "1"},
    "fit_test_saddle": {"sparse_infill_density": "25%", "extruder": "1"},
}

COUPON_OVERRIDES = {
    # Round 3: single-color PETG coupon -> every part on extruder 1 (Charcoal), infill/brim settings unchanged.
    k: {kk: ("1" if kk == "extruder" else vv) for kk, vv in v.items()}
    for k, v in PLATE_OVERRIDES.items()
}

for span in Q.RAIL_VARIANTS:
    pname = f"plate_{span}mm_kit"
    od1 = os.path.join(WORK, f"{pname}_p1")
    od2 = os.path.join(WORK, f"{pname}_p2")
    sp = Q.rail_specs(span)
    desc = (f"Round 3 single-plate P1S + AMS kit: {span}mm open-ended rail + face-down AMS branding insert + "
            f"2x removable end stops + 2x positive-retraction carriages (PCB {sp['min_pcb_mm']:.0f}-{sp['max_pcb_mm']:.0f}mm). 0 supports.")
    run_orca([
        "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['25_ams']}",
        "--load-filaments", FIL_ARG,
        "--arrange", "1",
        "--export-3mf", f"{pname}.3mf",
        os.path.join(BUILD, f"rail_{span}mm.stl"),
        INSERT_INPUT_3MFS[span],
    ] + CARRIAGE_AND_STOPS_STLS, od1)
    p1 = os.path.join(od1, f"{pname}.3mf")
    patch_3mf(p1, f"Quick-Lock R3 - {span}mm Complete P1S Kit", desc, per_obj_overrides=PLATE_OVERRIDES)
    run_orca([
        "--arrange", "1", "--slice", "0", "--export-statistics",
        "--export-3mf", f"{pname}.3mf",
        p1,
    ], od2)
    dst = os.path.join(OUT_PLATES, f"{pname}.3mf")
    shutil.copy2(os.path.join(od2, f"{pname}.3mf"), dst)
    patch_3mf(dst, f"Quick-Lock R3 - {span}mm Complete P1S Kit", desc)
    st = parse_slice_stats(od2)
    with zipfile.ZipFile(dst) as zf:
        ms = zf.read("Metadata/model_settings.config").decode("utf-8")
        st["ams_slots_verified"] = [f'key="extruder" value="{i}"' in ms for i in (1, 2, 3)]
        st["has_40_override"] = 'key="sparse_infill_density" value="40%"' in ms
    report["plates"][pname] = st
    hrs, mins = divmod(st["time_min"], 60)
    print(f"  {pname:22s}: plates={st['plates']} | {int(hrs)}h {mins:4.1f}m ({st['time_min']:5.1f}m) | "
          f"total={st['total_g']:6.2f}g (C={st['per_slot_g'][0]:.1f}, W={st['per_slot_g'][1]:.1f}, O={st['per_slot_g'][2]:.1f}) | "
          f"swaps={st['ams_swaps']} | sup={st['support_g']}g")

# Fit-Test Mechanical Validation Coupon Plate!
pname_ft = "plate_fit_test_coupon"
od_ft1 = os.path.join(WORK, f"{pname_ft}_p1")
od_ft2 = os.path.join(WORK, f"{pname_ft}_p2")
ft_stls = [
    os.path.join(BUILD, "fit_test_base.stl"),
    os.path.join(BUILD, "fit_test_saddle.stl"),
    dup_stl("end_stop",  "ft_end_stop"),
    dup_stl("cam_lever", "ft_cam_lever"),
    dup_stl("pawl",      "ft_pawl"),
    dup_stl("pivot_pin", "ft_pivot_pin"),
    dup_stl("thumb_nut", "ft_thumb_nut"),
]
desc_ft = "Round 3 single-color Charcoal PETG mechanical validation coupon (0 AMS swaps): tests dovetail sliding fit, removable end-stop snap, positive cam-pawl lock with vertical pawl guide, and M14x2.5 thread/nut. Saddle retains a 6 mm structural bridge above the cam bay."
run_orca([
    "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['25_single']}",
    "--load-filaments", FIL_ARG,
    "--arrange", "1",
    "--export-3mf", f"{pname_ft}.3mf",
] + ft_stls, od_ft1)
p1_ft = os.path.join(od_ft1, f"{pname_ft}.3mf")
patch_3mf(p1_ft, "Quick-Lock R3 - Fit-Test Mechanical Validation Coupon", desc_ft, per_obj_overrides=COUPON_OVERRIDES)
run_orca(["--arrange", "1", "--slice", "0", "--export-statistics", "--export-3mf", f"{pname_ft}.3mf", p1_ft], od_ft2)
dst_ft = os.path.join(OUT_PLATES, f"{pname_ft}.3mf")
shutil.copy2(os.path.join(od_ft2, f"{pname_ft}.3mf"), dst_ft)
patch_3mf(dst_ft, "Quick-Lock R3 - Fit-Test Mechanical Validation Coupon", desc_ft)
st_ft = parse_slice_stats(od_ft2)
with zipfile.ZipFile(dst_ft) as zf:
    ms_ft = zf.read("Metadata/model_settings.config").decode("utf-8")
    proj_ft = zf.read("Metadata/project_settings.config").decode("utf-8")
st_ft["extruders_used"] = sorted(set(re.findall(r'key="extruder" value="(\d+)"', ms_ft)))
st_ft["prime_tower_enabled"] = (json.loads(proj_ft).get("enable_prime_tower") if proj_ft.strip().startswith("{") else None)
report["plates"][pname_ft] = st_ft
hrs, mins = divmod(st_ft["time_min"], 60)
print(f"  {pname_ft:22s}: plates={st_ft['plates']} | {int(hrs)}h {mins:4.1f}m ({st_ft['time_min']:5.1f}m) | "
      f"total={st_ft['total_g']:6.2f}g (C={st_ft['per_slot_g'][0]:.1f}, W={st_ft['per_slot_g'][1]:.1f}, O={st_ft['per_slot_g'][2]:.1f}) | "
      f"swaps={st_ft['ams_swaps']} | sup={st_ft['support_g']}g")

# ============================== 3. ASSEMBLED VISUAL REFERENCE 3MF ==============================
print("\n=== 3. EXPORTING ASSEMBLED VISUAL REFERENCE 3MF (150mm + RP-TRAIN-001 @ 30 DEG) ===")
asm_dir = os.path.join(WORK, "assembled_stls")
os.makedirs(asm_dir, exist_ok=True)
P_asm = Q.assembled(rail_span=150, pcb_w=50.0, tilt_deg=30.0, lever_angle_deg=0.0, include_board=True, include_end_stops=True)
asm_stls = []
for n, s in P_asm.items():
    p = os.path.join(asm_dir, f"{n}.stl")
    cq.exporters.export(s, p, tolerance=0.05)
    asm_stls.append(p)
od_asm = os.path.join(WORK, "assembled_out")
run_orca([
    "--load-settings", f"{MACHINE_PATH};{PROC_PATHS['25_ams']}",
    "--load-filaments", FIL_ARG,
    "--arrange", "0",
    "--export-3mf", "assembled_150mm_with_rp_train_001.3mf",
] + asm_stls, od_asm)
dst_asm = os.path.join(OUT_3MF, "assembled_150mm_with_rp_train_001.3mf")
shutil.copy2(os.path.join(od_asm, "assembled_150mm_with_rp_train_001.3mf"), dst_asm)
patch_3mf(dst_asm, "Quick-Lock R3 - Assembled 150mm with RP-TRAIN-001 (30 deg)",
          "Visual assembly reference (not for printing) showing 150mm rail, face-down branding insert, removable end stops, 2x carriages, and RP-TRAIN-001 at 30 deg detent.",
          per_obj_overrides={
              "insert_logo": {"extruder": "2"},
              "cam_lever": {"extruder": "3"},
              "pawl": {"extruder": "3"},
              "thumb_nut": {"extruder": "3"},
          })
print("  Wrote:", dst_asm, f"({os.path.getsize(dst_asm)//1024} KB)")

json.dump(report, open(os.path.join(OUT_3MF, "slice_report.json"), "w"), indent=2)
print("DONE. Saved 3mf/slice_report.json")
