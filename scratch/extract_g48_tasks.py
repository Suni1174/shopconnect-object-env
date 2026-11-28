import re
from pathlib import Path

content = Path("docs/G4_8_BENCHMARK_CONSTRUCT_VALIDITY_AUDIT.md").read_text(encoding="utf-8")

# Let's extract table rows or task paragraphs
rows = re.findall(r'\|\s*\*\*(task_\d\d[^\*]*)\*\*\s*\|([^|\n]+)\|([^|\n]+)\|([^|\n]+)\|([^|\n]+)\|([^|\n]+)\|([^|\n]+)\|', content)
print(f"Found {len(rows)} table entries in G4.8 audit doc:")
for r in rows:
    tid = r[0].strip()
    cat = r[1].strip()
    fix = r[2].strip()
    target = r[3].strip()
    core = r[4].strip()
    trap = r[5].strip()
    primary = r[6].strip()
    print(f"ID: {tid} | Category: {cat} | Primary: {primary}")
