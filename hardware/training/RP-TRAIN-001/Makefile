# Reproducible build & validation pipeline for RackPower RP-TRAIN-001 Rev A
# Tested with KiCad 9.0.2, Python 3.13, fonttools, reportlab, Pillow, gerbv, poppler-utils
.PHONY: all schematic pcb validate fab renders docs

all: schematic pcb validate fab renders docs

schematic:
	python3 scripts/gen_schematic.py
	kicad-cli sch erc --severity-all --format report -o docs/erc_report.rpt kicad/RP-TRAIN-001.kicad_sch
	kicad-cli sch export netlist -o kicad/RP-TRAIN-001.net kicad/RP-TRAIN-001.kicad_sch
	kicad-cli sch export pdf -o docs/RP-TRAIN-001_schematic.pdf kicad/RP-TRAIN-001.kicad_sch

pcb:
	python3 scripts/build_pcb.py
	kicad-cli pcb drc --severity-all --format report -o docs/drc_report.rpt kicad/RP-TRAIN-001.kicad_pcb

validate:
	python3 scripts/verify_netlist.py
	python3 scripts/gen_evidence.py

fab:
	mkdir -p fab/stencil
	kicad-cli pcb export gerbers --output fab/ --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --use-drill-file-origin --subtract-soldermask kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb export drill --output fab/ --format excellon --excellon-units mm --generate-map --map-format pdf kicad/RP-TRAIN-001.kicad_pcb
	cp fab/RP-TRAIN-001-F_Paste.gtp fab/RP-TRAIN-001-Edge_Cuts.gm1 fab/stencil/
	gerbv -x png -D 300 -b "#1c1230" -o renders/gerbv_top_check.png -f "#ffffffcc" fab/RP-TRAIN-001-Edge_Cuts.gm1 -f "#d4a840cc" fab/RP-TRAIN-001-F_Cu.gtl -f "#8040c066" fab/RP-TRAIN-001-F_Mask.gts -f "#ffffffee" fab/RP-TRAIN-001-F_Silkscreen.gto -f "#00e5ffaa" fab/RP-TRAIN-001-F_Paste.gtp

renders:
	kicad-cli pcb export pdf -o docs/RP-TRAIN-001_placement.pdf --layers "F.Fab,F.SilkS,F.CrtYd,Edge.Cuts" --include-border-title kicad/RP-TRAIN-001.kicad_pcb
	pdftoppm -png -r 200 -singlefile docs/RP-TRAIN-001_placement.pdf docs/RP-TRAIN-001_placement
	kicad-cli pcb render --side top --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_top.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side bottom --width 1800 --height 1800 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_bottom.png kicad/RP-TRAIN-001.kicad_pcb
	kicad-cli pcb render --side top --rotate "325,0,28" --perspective --width 1800 --height 1400 --quality high --preset follow_plot_settings --background opaque -o renders/RP-TRAIN-001_angled.png kicad/RP-TRAIN-001.kicad_pcb

docs:
	python3 scripts/gen_docs.py
