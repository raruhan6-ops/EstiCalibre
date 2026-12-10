"""Turn [@key; @key] citations into NAAR numbered citations in order of first use."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from references import REFS

src = Path(__file__).with_name("paper_combined_source.md").read_text(encoding="utf-8")
order = []
def num(m):
    keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
    out = []
    for k in keys:
        if k not in REFS: raise SystemExit(f"undefined reference: {k}")
        if k not in order: order.append(k)
        out.append(order.index(k) + 1)
    return "[" + ", ".join(str(n) for n in sorted(set(out))) + "]"
text = re.sub(r"\[(@[^\]]+)\]", num, src)
unused = sorted(set(REFS) - set(order))
if unused: raise SystemExit(f"unused references: {unused}")
reflist = "\n".join(f"[{i}] {REFS[k]}" for i, k in enumerate(order, 1))
text = text.replace("# Back matter", "# Back matter", 1) + "\n# References\n\n" + reflist + "\n"
Path(__file__).with_name("paper_combined_numbered.md").write_text(text, encoding="utf-8")
print(len(order), "references numbered")
