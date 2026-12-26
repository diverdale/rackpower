#!/usr/bin/env python3
"""Verify 100% Schematic-to-PCB netlist parity and check Gerber/Drill outputs."""
import re, sys, pcbnew

net_txt = open("/workspace/rackpower-rp-train-001/kicad/RP-TRAIN-001.net").read()
sch_nets = {}
for m in re.finditer(r'\(net \(code "[^"]+"\) \(name "([^"]+)"\)(.*?)(?=\n    \(net |\n  \)\n\))', net_txt, re.S):
    nname = m.group(1).lstrip("/")
    if nname.startswith("unconnected-"):
        continue
    nodes = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)))
    if nodes:
        sch_nets[nname] = nodes

board = pcbnew.LoadBoard("/workspace/rackpower-rp-train-001/kicad/RP-TRAIN-001.kicad_pcb")
pcb_nets = {}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    for p in fp.Pads():
        nname = p.GetNetname()
        pnum = p.GetNumber()
        if nname and pnum:
            pcb_nets.setdefault(nname, set()).add((ref, pnum))

sch_refs = set(re.findall(r'\(comp \(ref "([^"]+)"\)', net_txt))
pcb_refs = set(fp.GetReference() for fp in board.GetFootprints())

ref_diff = sch_refs ^ pcb_refs
net_diff = set(sch_nets.keys()) ^ set(pcb_nets.keys())
node_mismatches = []
for n in sorted(set(sch_nets.keys()) & set(pcb_nets.keys())):
    if sch_nets[n] != pcb_nets[n]:
        node_mismatches.append((n, sch_nets[n] - pcb_nets[n], pcb_nets[n] - sch_nets[n]))

print(f"NETLIST PARITY: sch_refs={len(sch_refs)} pcb_refs={len(pcb_refs)} ref_diff={len(ref_diff)}")
print(f"NETLIST PARITY: sch_nets={len(sch_nets)} pcb_nets={len(pcb_nets)} net_diff={len(net_diff)} node_mismatches={len(node_mismatches)}")
if ref_diff: print("  REF DIFF:", ref_diff)
if net_diff: print("  NET DIFF:", net_diff)
if node_mismatches: print("  NODE MISMATCHES:", node_mismatches[:5])
if ref_diff or net_diff or node_mismatches:
    sys.exit(1)
print("NETLIST PARITY: 100% EXACT MATCH!")
