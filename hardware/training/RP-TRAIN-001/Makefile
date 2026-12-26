# Reproducible, parallel-safe build & validation pipeline for RackPower RP-TRAIN-001 Rev A
# Supported release toolchain: KiCad 9.0.2, Python 3.13, fonttools, reportlab, Pillow, gerbv, poppler-utils
PCB := kicad/RP-TRAIN-001.kicad_pcb
SCH := kicad/RP-TRAIN-001.kicad_sch
.DEFAULT_GOAL := all
.PHONY: all schematic pcb regenerate validate prepare-release fab renders docs bench-map clean

all: fab renders docs bench-map

# Editing source files must not silently overwrite them. Regeneration is explicit.
schematic:
	python3 scripts/gen_schematic.py

pcb: schematic
	python3 scripts/build_pcb.py

regenerate: prepare-release pcb
	$(MAKE) all

# One shared, fresh gate under make -j; never trust cached validation stamps.
# A failed fabrication build must not leave a stale fab directory behind.
prepare-release:
ifneq ($(filter all fab regenerate,$(or $(MAKECMDGOALS),all)),)
	rm -rf fab .fab-stage
	rm -f renders/gerbv_top_check.png
endif

validate: prepare-release
	kicad-cli sch erc --severity-all --exit-code-violations --format report -o docs/erc_report.rpt $(SCH)
	kicad-cli sch export netlist --format kicadxml -o kicad/RP-TRAIN-001.xml $(SCH)
	kicad-cli sch export netlist -o kicad/RP-TRAIN-001.net $(SCH)
	kicad-cli pcb drc --severity-all --exit-code-violations --format report -o docs/drc_report.rpt $(PCB)
	kicad-cli pcb drc --severity-all --schematic-parity --format report -o docs/drc_parity_report.rpt $(PCB)
	python3 scripts/verify_netlist.py
	python3 scripts/gen_evidence.py
	kicad-cli sch export pdf -o docs/RP-TRAIN-001_schematic.pdf $(SCH)

# Stage output and publish only after exports and the Gerber re-import succeed.
fab: validate
	rm -rf .fab-stage && mkdir -p .fab-stage/stencil
	kicad-cli pcb export gerbers --output .fab-stage/ --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --use-drill-file-origin --subtract-soldermask $(PCB)
	kicad-cli pcb export drill --output .fab-stage/ --format excellon --excellon-units mm --generate-map --map-format pdf $(PCB)
	cp .fab-stage/RP-TRAIN-001-F_Paste.gtp .fab-stage/RP-TRAIN-001-Edge_Cuts.gm1 .fab-stage/stencil/
	gerbv -x png -D 300 -b "#1c1230" -o renders/gerbv_top_check.png -f "#ffffffcc" .fab-stage/RP-TRAIN-001-Edge_Cuts.gm1 -f "#d4a840cc" .fab-stage/RP-TRAIN-001-F_Cu.gtl -f "#8040c066" .fab-stage/RP-TRAIN-001-F_Mask.gts -f "#ffffffee" .fab-stage/RP-TRAIN-001-F_Silkscreen.gto -f "#00e5ffaa" .fab-stage/RP-TRAIN-001-F_Paste.gtp
	mv .fab-stage fab

renders: validate
	kicad-cli pcb export pdf -o docs/RP-TRAIN-001_placement.pdf --layers "F.Fab,F.SilkS,F.CrtYd,Edge.Cuts" --include-border-title kicad/RP-TRAIN-001.kicad_pcb
	pdftoppm -png -r 200 -singlefile docs/RP-TRAIN-001_placement.pdf docs/RP-TRAIN-001_placement
	kicad-cli pcb render --side top --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_top.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side bottom --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_bottom.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side top --rotate "325,0,28" --perspective --width 1800 --height 1400 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_angled.png kicad/RP-TRAIN-001.kicad_pcb

docs: validate scripts/gen_docs.py
	python3 scripts/gen_docs.py

bench-map: validate scripts/gen_bench_map.py
	python3 scripts/gen_bench_map.py
	pdftoppm -png -r 300 -singlefile docs/RP-TRAIN-001_Bench_Map.pdf docs/RP-TRAIN-001_Bench_Map

clean:
	rm -rf .build .fab-stage fab
	rm -f renders/gerbv_top_check.png
