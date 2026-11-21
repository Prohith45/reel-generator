import re
from pathlib import Path

html = Path("projects/qr_code_magic/index.html").read_text(encoding="utf-8")
matches = re.findall(r'font-size[:=]["\']?([0-9]+)', html)
sizes = sorted(list(set(int(s) for s in matches)))
print("All font sizes found in qr_code_magic/index.html:", sizes)
small = [s for s in sizes if s < 24]
print("Sub-24px sizes:", small)
