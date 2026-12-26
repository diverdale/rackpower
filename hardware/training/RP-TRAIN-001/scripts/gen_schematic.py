#!/usr/bin/env python3
"""Generate complete, ERC-clean, self-contained KiCad 9 schematic for RackPower RP-TRAIN-001 Rev A."""
import json, os, uuid

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = str(ROOT / "kicad")
SCH_PATH = os.path.join(OUT_DIR, "RP-TRAIN-001.kicad_sch")
SYM_PATH = os.path.join(OUT_DIR, "RP.kicad_sym")
TBL_PATH = os.path.join(OUT_DIR, "sym-lib-table")
PRO_PATH = os.path.join(OUT_DIR, "RP-TRAIN-001.kicad_pro")
MANIFEST_PATH = os.path.join(OUT_DIR, "net_manifest.json")

def uid(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "rackpower.rp-train-001.v2." + seed))

def g(n):
    return round(n * 2.54, 4)

def sym_box(name, ref_prefix, pins, w_units=4, include_lib_prefix=True):
    w = g(w_units)
    left = [p for p in pins if p[2] == 'L']
    right = [p for p in pins if p[2] == 'R']
    n_side = max(len(left), len(right), 1)
    half_h = g(max(1, (n_side // 2) + 1))
    sym_id = f"RP:{name}" if include_lib_prefix else name
    lines = [
        f'    (symbol "{sym_id}"',
        f'      (pin_names (offset 1.016))',
        f'      (exclude_from_sim no) (in_bom yes) (on_board yes)',
        f'      (property "Reference" "{ref_prefix}" (at 0 {half_h + 1.27:.4f} 0) (effects (font (size 1.27 1.27))))',
        f'      (property "Value" "{name}" (at 0 {-half_h - 1.27:.4f} 0) (effects (font (size 1.27 1.27))))',
        f'      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'      (symbol "{name}_0_1"',
        f'        (rectangle (start {-w/2:.4f} {half_h:.4f}) (end {w/2:.4f} {-half_h:.4f}) (stroke (width 0.254) (type default)) (fill (type background)))',
        f'      )',
        f'      (symbol "{name}_1_1"',
    ]
    pin_pos = {}
    for idx, (num, pname, side, _) in enumerate(left):
        y = g((len(left) // 2) - idx)
        x = -(w / 2.0) - 2.54
        lines.append(f'        (pin passive line (at {x:.4f} {y:.4f} 0) (length 2.54) (name "{pname}" (effects (font (size 1.016 1.016)))) (number "{num}" (effects (font (size 1.016 1.016)))))')
        pin_pos[str(num)] = (x, y)
    for idx, (num, pname, side, _) in enumerate(right):
        y = g((len(right) // 2) - idx)
        x = (w / 2.0) + 2.54
        lines.append(f'        (pin passive line (at {x:.4f} {y:.4f} 180) (length 2.54) (name "{pname}" (effects (font (size 1.016 1.016)))) (number "{num}" (effects (font (size 1.016 1.016)))))')
        pin_pos[str(num)] = (x, y)
    lines.append('      )')
    lines.append('    )')
    return "\n".join(lines), pin_pos

LIB_DEFS_SCH = {}
LIB_DEFS_FILE = {}
PIN_MAPS = {}

def reg(name, ref_prefix, pins, w_units=4):
    s1, pm = sym_box(name, ref_prefix, pins, w_units=w_units, include_lib_prefix=True)
    s2, _  = sym_box(name, ref_prefix, pins, w_units=w_units, include_lib_prefix=False)
    LIB_DEFS_SCH[name] = s1
    LIB_DEFS_FILE[name] = s2
    PIN_MAPS[name] = pm

reg("R", "R", [("1","1","L",0),("2","2","R",0)], w_units=2)
reg("LED", "D", [("1","K","L",0),("2","A","R",0)], w_units=2)
reg("TP", "TP", [("1","1","L",0)], w_units=2)
reg("MH", "H", [], w_units=2)
reg("Q_NPN", "Q", [("1","B","L",0),("2","E","L",1),("3","C","R",0)], w_units=4)
reg("SOT23_6", "U", [("1","1","L",0),("2","2","L",1),("3","3","L",2),("6","6","R",0),("5","5","R",1),("4","4","R",2)], w_units=4)
reg("SOIC8", "U", [(str(i),str(i),"L",i-1) for i in range(1,5)] + [(str(9-i),str(9-i),"R",i-1) for i in range(1,5)], w_units=4)
reg("TSSOP16", "U", [(str(i),str(i),"L",i-1) for i in range(1,9)] + [(str(17-i),str(17-i),"R",i-1) for i in range(1,9)], w_units=6)
reg("QFN16_EP", "U", [(str(i),str(i),"L",i-1) for i in range(1,9)] + [("17","EP","L",8)] + [(str(17-i),str(17-i),"R",i-1) for i in range(1,9)], w_units=6)
reg("HDR_1x2", "J", [("1","1","L",0),("2","2","L",1)], w_units=4)
reg("HDR_1x8", "J", [(str(i),str(i),"L",i-1) for i in range(1,9)], w_units=4)
reg("HDR_2x8", "J", [(str(i),str(i),"L",i-1) for i in range(1,9)] + [(str(i+8),str(i+8),"R",i-1) for i in range(1,9)], w_units=4)
reg("USBC_16P", "J", [
    ("A1","A1","L",0),("B12","B12","L",1),("A4","A4","L",2),("B9","B9","L",3),
    ("B8","B8","L",4),("A5","A5","L",5),("B7","B7","L",6),("A6","A6","L",7),("S1","SHLD","L",8),
    ("A7","A7","R",0),("B6","B6","R",1),("A8","A8","R",2),("B5","B5","R",3),
    ("A9","A9","R",4),("B4","B4","R",5),("A12","A12","R",6),("B1","B1","R",7),
], w_units=6)
reg("USBC_24P", "J", [
    (f"A{i}",f"A{i}","L",i-1) for i in range(1,13)
] + [("S1","SHLD","L",12)] + [
    (f"B{i}",f"B{i}","R",i-1) for i in range(1,13)
], w_units=6)

elements = []
manifest = {"components": {}, "tp_map": {}}

def add_inst(sym, ref, val, fp, gx, gy, pin_nets, mpn="", lcsc="", ds="", in_bom=True):
    x, y = g(gx), g(gy)
    manifest["components"][ref] = {
        "sym": sym, "value": val, "footprint": fp,
        "pin_nets": pin_nets, "mpn": mpn, "lcsc": lcsc, "datasheet": ds, "in_bom": in_bom
    }
    lines = [
        f'  (symbol (lib_id "RP:{sym}") (at {x:.4f} {y:.4f} 0) (unit 1)',
        f'    (exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp no)',
        f'    (uuid "{uid("sym." + ref)}")',
        f'    (property "Reference" "{ref}" (at {x:.4f} {y-2.54:.4f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{val}" (at {x:.4f} {y+2.54:.4f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{fp}" (at {x:.4f} {y:.4f} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "Datasheet" "{ds}" (at {x:.4f} {y:.4f} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
    ]
    if mpn:
        lines.append(f'    (property "MPN" "{mpn}" (at {x:.4f} {y:.4f} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    if lcsc:
        lines.append(f'    (property "LCSC" "{lcsc}" (at {x:.4f} {y:.4f} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    for pnum in PIN_MAPS[sym]:
        lines.append(f'    (pin "{pnum}" (uuid "{uid("pin."+ref+"."+pnum)}"))')
    lines.append(f'    (instances (project "RP-TRAIN-001" (path "/{uid("root")}" (reference "{ref}") (unit 1))))')
    lines.append('  )')
    elements.append("\n".join(lines))

    for pnum, (px, py) in PIN_MAPS[sym].items():
        wx = round(x + px, 4)
        wy = round(y - py, 4)
        net = pin_nets.get(pnum)
        if net is None:
            elements.append(f'  (no_connect (at {wx:.4f} {wy:.4f}) (uuid "{uid("nc."+ref+"."+pnum)}"))')
        else:
            dx = -2.54 if px < 0 else 2.54
            lx = round(wx + dx, 4)
            ang = 180 if px < 0 else 0
            elements.append(f'  (wire (pts (xy {wx:.4f} {wy:.4f}) (xy {lx:.4f} {wy:.4f})) (stroke (width 0) (type default)) (uuid "{uid("w."+ref+"."+pnum)}"))')
            elements.append(f'  (global_label "{net}" (shape passive) (at {lx:.4f} {wy:.4f} {ang}) (effects (font (size 1.016 1.016)) (justify {"right" if px < 0 else "left"})) (uuid "{uid("gl."+ref+"."+pnum)}"))')

tp_counter = [0]
def add_tp(net, gx, gy, tag=None):
    tp_counter[0] += 1
    ref = f"TP{tp_counter[0]}"
    add_inst("TP", ref, net, "RP:TestPoint_Pad_D1.0mm_Tight", gx, gy, {"1": net}, in_bom=False)
    manifest["tp_map"][tag or net] = ref
    return ref

FP_1206 = "Resistor_SMD:R_1206_3216Metric"
FP_0805 = "Resistor_SMD:R_0805_2012Metric"
FP_0603 = "Resistor_SMD:R_0603_1608Metric"
FP_0402 = "Resistor_SMD:R_0402_1005Metric"

pairs = [
    ("R1","R2","1.0k",FP_1206,"RC1206FR-071KL","C131398","R12_A","R12_MID","R12_B", 10),
    ("R3","R4","2.2k",FP_0805,"0805W8F2201T5E","C17520","R34_A","R34_MID","R34_B", 16),
    ("R5","R6","4.7k",FP_0603,"0603WAF4701T5E","C23162","R56_A","R56_MID","R56_B", 22),
    ("R7","R8","10k",FP_0402,"RC0402FR-0710KL","C60490","R78_A","R78_MID","R78_B", 28),
]
for ra, rb, val, fp, mpn, lcsc, na, nm, nb, gy in pairs:
    add_tp(na, 10, gy)
    add_inst("R", ra, val, fp, 18, gy, {"1": na, "2": nm}, mpn=mpn, lcsc=lcsc)
    add_inst("R", rb, val, fp, 28, gy, {"1": nm, "2": nb}, mpn=mpn, lcsc=lcsc)
    add_tp(nb, 38, gy)

for idx, (ref, val, fp, mpn, lcsc) in enumerate([
    ("R9","1.0k",FP_1206,"RC1206FR-071KL","C131398"),
    ("R10","2.2k",FP_0805,"0805W8F2201T5E","C17520"),
    ("R11","4.7k",FP_0603,"0603WAF4701T5E","C23162"),
    ("R12","10k",FP_0402,"RC0402FR-0710KL","C60490"),
]):
    add_inst("R", ref, val, fp, 50, 10 + idx * 6, {}, mpn=mpn, lcsc=lcsc)

add_tp("THM_PLANE", 64, 10)
add_inst("R", "R13", "1.0k", FP_1206, 74, 10, {"1": "THM_PLANE", "2": "THM_R13"}, mpn="RC1206FR-071KL", lcsc="C131398")
add_tp("THM_R13", 84, 10)
add_inst("R", "R14", "1.0k", FP_1206, 74, 16, {"1": "THM_PLANE", "2": "THM_R14"}, mpn="RC1206FR-071KL", lcsc="C131398")
add_tp("THM_R14", 84, 16)

add_inst("HDR_1x2", "J5", "5V_LED_PWR", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", 66, 26, {"1": "LED_5V", "2": "LED_GND"}, mpn="B-2100S08P-A110", lcsc="C124381")
add_inst("R", "R15", "330R", FP_0805, 76, 26, {"1": "LED_5V", "2": "LED_A"}, mpn="0805W8F3300T5E", lcsc="C17630")
add_inst("LED", "D1", "GREEN", "LED_SMD:LED_0805_2012Metric", 86, 26, {"2": "LED_A", "1": "LED_GND"}, mpn="LTST-C170KGKT", lcsc="C98221")

add_inst("Q_NPN", "Q1", "MMBT3904", "Package_TO_SOT_SMD:SOT-23", 14, 42, {"1": "Q1_B", "2": "Q1_E", "3": "Q1_C"}, mpn="MMBT3904LT1G", lcsc="C81464")
for i, n in enumerate(["Q1_B", "Q1_E", "Q1_C"]):
    add_tp(n, 26, 39 + i * 3)

add_inst("SOT23_6", "U1", "SN74LVC2G04", "Package_TO_SOT_SMD:SOT-23-6", 42, 44, {str(i): f"U1_P{i}" for i in range(1,7)}, mpn="SN74LVC2G04DBVR", lcsc="C10428")
for i in range(1, 7):
    add_tp(f"U1_P{i}", 54, 36 + (i - 1) * 3)

add_inst("SOIC8", "U2", "LM358DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 72, 44, {str(i): f"U2_P{i}" for i in range(1,9)}, mpn="LM358DR", lcsc="C5423")
add_inst("HDR_1x8", "J3", "SOIC8_HDR", "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical", 88, 44, {str(i): f"U2_P{i}" for i in range(1,9)}, mpn="B-2100S08P-A110", lcsc="C124381")

add_inst("TSSOP16", "U3", "SN74HC595PWR", "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", 16, 68, {str(i): f"U3_P{i}" for i in range(1,17)}, mpn="SN74HC595PWR", lcsc="C273642")
j4_nets = {}
for k in range(8):
    j4_nets[str(2*k + 2)] = f"U3_P{k+1}"
    j4_nets[str(2*k + 1)] = f"U3_P{16-k}"
add_inst("HDR_2x8", "J4", "TSSOP16_HDR", "RP:PinHeader_2x08_P2.54mm_Vertical_Compact", 34, 68, j4_nets, mpn="HX PZ2.54-2x8P ZZ", lcsc="C32713281")

qfn_nets = {str(i): f"QFN_P{i}" for i in range(1, 17)}
qfn_nets["17"] = "QFN_EP"
add_inst("QFN16_EP", "U4", "HG74HC595LQ", "RP:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm_Windowpane55", 58, 68, qfn_nets, mpn="HG74HC595LQ/TR", lcsc="C53200146")
for i in range(1, 17):
    col = 0 if i <= 8 else 1
    row = (i - 1) % 8
    add_tp(f"QFN_P{i}", 74 + col * 10, 58 + row * 3)
add_tp("QFN_EP", 74, 84)

j1_nets = {
    "A1": "U16_GND_L", "B12": "U16_GND_L",
    "A4": "U16_VBUS_L", "B9": "U16_VBUS_L",
    "B8": "U16_SBU2", "A5": "U16_CC1",
    "B7": "U16_DN2", "A6": "U16_DP1",
    "A7": "U16_DN1", "B6": "U16_DP2",
    "A8": "U16_SBU1", "B5": "U16_CC2",
    "A9": "U16_VBUS_R", "B4": "U16_VBUS_R",
    "A12": "U16_GND_R", "B1": "U16_GND_R",
    "S1": "U16_SHLD",
}
add_inst("USBC_16P", "J1", "TYPE-C-31-M-12", "RP:USB_C_Receptacle_HRO_TYPE-C-31-M-12_2020", 16, 98, j1_nets, mpn="TYPE-C-31-M-12", lcsc="C165948")
j1_tp_list = ["U16_GND_L","U16_VBUS_L","U16_SBU2","U16_CC1","U16_DN2","U16_DP1","U16_DN1","U16_DP2","U16_SBU1","U16_CC2","U16_VBUS_R","U16_GND_R","U16_SHLD"]
for idx, n in enumerate(j1_tp_list):
    col = 0 if idx < 7 else 1
    row = idx % 7
    add_tp(n, 34 + col * 10, 90 + row * 3)

j2_nets = {f"A{i}": f"U24_A{i}" for i in range(1, 13)}
j2_nets.update({f"B{i}": f"U24_B{i}" for i in range(1, 13)})
j2_nets["S1"] = "U24_SHLD"
add_inst("USBC_24P", "J2", "DX07S024WJ3R400", "Connector_USB:USB_C_Receptacle_JAE_DX07S024WJ3R400", 62, 98, j2_nets, mpn="DX07S024WJ3R400", lcsc="C5159529")
for i in range(1, 13):
    add_tp(f"U24_A{i}", 80, 86 + (i - 1) * 2)
    add_tp(f"U24_B{i}", 90, 86 + (i - 1) * 2)
add_tp("U24_SHLD", 80, 111)

for i in range(1, 5):
    add_inst("MH", f"H{i}", "M2.5_NPTH", "MountingHole:MountingHole_2.7mm_M2.5", 98 + (i-1)*4, 10, {}, in_bom=False)

sch = f"""(kicad_sch
  (version 20250114)
  (generator "rackpower_gen")
  (generator_version "9.0")
  (uuid "{uid("root")}")
  (paper "A3")
  (title_block
    (title "RP-TRAIN-001 SMD Qualification PCB")
    (date "2026-12-26")
    (rev "A")
    (company "RackPower Labs")
    (comment 1 "Sprint 000 - SMD Assembly Qualification")
    (comment 2 "OSH Park 2-Layer 50x50mm FR4 ENIG")
  )
  (lib_symbols
{chr(10).join(LIB_DEFS_SCH.values())}
  )
{chr(10).join(elements)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
"""

sym_lib = f"""(kicad_symbol_lib
  (version 20241209)
  (generator "rackpower_gen")
  (generator_version "9.0")
{chr(10).join(LIB_DEFS_FILE.values())}
)
"""

kiprj = "$" + "{KIPRJMOD}"
sym_tbl = f"""(sym_lib_table
  (version 7)
  (lib (name "RP")(type "KiCad")(uri "{kiprj}/RP.kicad_sym")(options "")(descr "RackPower RP-TRAIN-001 symbols"))
)
"""

os.makedirs(OUT_DIR, exist_ok=True)
with open(SCH_PATH, "w") as f: f.write(sch)
with open(SYM_PATH, "w") as f: f.write(sym_lib)
with open(TBL_PATH, "w") as f: f.write(sym_tbl)
with open(MANIFEST_PATH, "w") as f: json.dump(manifest, f, indent=2)

pro = {
  "board": {
    "design_settings": {
      "defaults": {
        "board_outline_line_width": 0.1,
        "copper_line_width": 0.2,
        "silk_line_width": 0.15,
        "silk_text_size_h": 1.0,
        "silk_text_size_v": 1.0,
        "silk_text_thickness": 0.15
      },
      "rules": {
        "min_clearance": 0.1524,
        "min_connection": 0.1524,
        "min_copper_edge_clearance": 0.381,
        "min_hole_clearance": 0.1524,
        "min_hole_to_hole": 0.1524,
        "min_silk_clearance": 0.0,
        "min_text_height": 1.0,
        "min_text_thickness": 0.15,
        "min_through_hole_diameter": 0.254,
        "min_track_width": 0.1524,
        "min_via_annular_width": 0.127,
        "min_via_diameter": 0.508,
        "solder_mask_to_copper_clearance": 0.0
      }
    }
  },
  "meta": {"filename": "RP-TRAIN-001.kicad_pro", "version": 3},
  "net_settings": {
    "classes": [
      {
        "clearance": 0.1524,
        "name": "Default",
        "priority": 2147483647,
        "track_width": 0.2,
        "via_diameter": 0.6,
        "via_drill": 0.3
      }
    ],
    "meta": {"version": 4}
  },
  "schematic": {"erc": {"severity_overrides": {}}}
}
with open(PRO_PATH, "w") as f: json.dump(pro, f, indent=2)
print(f"Generated schematic with {len(manifest['components'])} components ({tp_counter[0]} test points)")
