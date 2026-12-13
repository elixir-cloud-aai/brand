"""Export every icon as a standalone SVG in four colours."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kit import ICONS, ROYAL, TEAL, ORANGE

out = Path(__file__).resolve().parents[1] / "out/icons-flat"
out.mkdir(parents=True, exist_ok=True)
for name, body in ICONS.items():
    for cname, col in (("royal", ROYAL), ("teal", TEAL), ("orange", ORANGE), ("white", "#FFFFFF")):
        (out / f"{name}-{cname}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="96" height="96" fill="none" '
            f'stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</svg>\n')
print(len(list(out.iterdir())))
