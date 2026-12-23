"""Check actual GUI technology selection; invoke with -nn tech.lyt design.def -r this.py."""

from pathlib import Path
import pya

root = Path(__file__).resolve().parents[1]
view = pya.Application.instance().main_window().current_view()
if view is None:
    raise RuntimeError("KLayout did not create a layout view")
layout = view.active_cellview().layout()
if view.active_cellview().technology != "edu14":
    raise RuntimeError("EDU14 technology was not selected")
if layout.top_cell() is None:
    raise RuntimeError("No design top cell was imported")
for number in range(1, 30):
    if layout.find_layer(number, 0) is None:
        raise RuntimeError(f"Missing physical layer {number}")
view.max_hier()
view.zoom_fit()
image = Path(globals().get("image_file", root / "build/klayout" / f"{layout.top_cell().name}.png"))
image.parent.mkdir(parents=True, exist_ok=True)
view.save_image(str(image), 1600, 1200)
print(f"EDU14 KLAYOUT GUI/TECHNOLOGY LOAD PASS: {image}")
