# Reproducible, parallel-safe build & validation pipeline for RackPower RP-TRAIN-001 Rev A
# Tested with KiCad 9.0.2, Python 3.13, fonttools, reportlab, Pillow, gerbv, poppler-utils
STAMP := .build
.PHONY: all schematic pcb validate fab renders docs bench-map clean

all: fab renders docs bench-map

$(STAMP)/erc.ok: scripts/gen_schematic.py
	@mkdir -p $(STAMP)
	python3 scripts/gen_schematic.py
	kicad-cli sch erc --severity-all --exit-code-violations --format report -o docs/erc_report.rpt kicad/RP-TRAIN-001.kicad_sch
	kicad-cli sch export netlist --format kicadxml -o kicad/RP-TRAIN-001.xml kicad/RP-TRAIN-001.kicad_sch
	kicad-cli sch export netlist -o kicad/RP-TRAIN-001.net kicad/RP-TRAIN-001.kicad_sch
	kicad-cli sch export pdf -o docs/RP-TRAIN-001_schematic.pdf kicad/RP-TRAIN-001.kicad_sch
	@touch $@

$(STAMP)/drc.ok: $(STAMP)/erc.ok scripts/build_pcb.py scripts/font_poly.py
	python3 scripts/build_pcb.py
	kicad-cli pcb drc --severity-all --exit-code-violations --format report -o docs/drc_report.rpt kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb drc --severity-all --schematic-parity --format report -o docs/drc_parity_report.rpt kicad/RP-TRAIN-001.kicad_pcb || true
	@touch $@

$(STAMP)/validate.ok: $(STAMP)/drc.ok scripts/verify_netlist.py scripts/gen_evidence.py
	python3 scripts/verify_netlist.py
	python3 scripts/gen_evidence.py
	@touch $@

schematic: $(STAMP)/erc.ok
pcb: $(STAMP)/drc.ok
validate: $(STAMP)/validate.ok

# Manufacturing artifacts are strictly gated on $(STAMP)/validate.ok (safe under make -j) and clean fab/ before export
fab: $(STAMP)/validate.ok
	rm -rf fab && mkdir -p fab/stencil
	kicad-cli pcb export gerbers --output fab/ --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --use-drill-file-origin --subtract-soldermask kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb export drill --output fab/ --format excellon --excellon-units mm --generate-map --map-format pdf kicad/RP-TRAIN-001.kicad_pcb
	cp fab/RP-TRAIN-001-F_Paste.gtp fab/RP-TRAIN-001-Edge_Cuts.gm1 fab/stencil/
	gerbv -x png -D 300 -b "#1c1230" -o renders/gerbv_top_check.png -f "#ffffffcc" fab/RP-TRAIN-001-Edge_Cuts.gm1 -f "#d4a840cc" fab/RP-TRAIN-001-F_Cu.gtl -f "#8040c066" fab/RP-TRAIN-001-F_Mask.gts -f "#ffffffee" fab/RP-TRAIN-001-F_Silkscreen.gto -f "#00e5ffaa" fab/RP-TRAIN-001-F_Paste.gtp

renders: $(STAMP)/validate.ok
	kicad-cli pcb export pdf -o docs/RP-TRAIN-001_placement.pdf --layers "F.Fab,F.SilkS,F.CrtYd,Edge.Cuts" --include-border-title kicad/RP-TRAIN-001.kicad_pcb
	pdftoppm -png -r 200 -singlefile docs/RP-TRAIN-001_placement.pdf docs/RP-TRAIN-001_placement
	kicad-cli pcb render --side top --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_top.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side bottom --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_bottom.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side top --rotate "325,0,28" --perspective --width 1800 --height 1400 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_angled.png kicad/RP-TRAIN-001.kicad_pcb

docs: $(STAMP)/validate.ok scripts/gen_docs.py
	python3 scripts/gen_docs.py

bench-map: $(STAMP)/validate.ok scripts/gen_bench_map.py
	python3 scripts/gen_bench_map.py
	pdftoppm -png -r 300 -singlefile docs/RP-TRAIN-001_Bench_Map.pdf docs/RP-TRAIN-001_Bench_Map

clean:
	rm -rf $(STAMP) fab
