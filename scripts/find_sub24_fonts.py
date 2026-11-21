import re
from pathlib import Path

html = Path("projects/qr_code_magic/index.html").read_text(encoding="utf-8")
for i, line in enumerate(html.splitlines()):
    m = re.findall(r'font-size[:=]["\']?([0-9]+)', line)
    for s in m:
        if int(s) < 24:
            print(f"Line {i+1:4d}: font-size={s} | {line.strip()[:100]}")
