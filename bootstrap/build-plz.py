#!/usr/bin/env python3
"""Build platform-landing-zone.local.yaml from the pinned Bicep starter example plus our overrides.

Usage:
  python3 bootstrap/build-plz.py bootstrap/client/platform-landing-zone.overrides.yaml \
      bootstrap/client/platform-landing-zone.local.yaml [starter-tag, default v2.5.0]

Only top-level `key: value` lines in the overrides file are applied. The script fails if an
override key is not in the starter example (catches typos and starter version drift).
"""
import re
import sys
import urllib.request

overrides_path, out_path = sys.argv[1], sys.argv[2]
tag = sys.argv[3] if len(sys.argv) > 3 else "v2.5.0"
url = f"https://raw.githubusercontent.com/Azure/alz-bicep-accelerator/{tag}/examples/platform-landing-zone.yaml"
src = urllib.request.urlopen(url, timeout=30).read().decode()

line_re = re.compile(r'^([a-z_]+):\s*(.*?)\s*(#.*)?$')
overrides = {}
for line in open(overrides_path):
    m = line_re.match(line)
    if m:
        overrides[m.group(1)] = m.group(2)

out, seen = [], set()
for line in src.splitlines():
    m = re.match(r'^([a-z_]+):', line)
    if m and m.group(1) in overrides:
        out.append(f"{m.group(1)}: {overrides[m.group(1)]}")
        seen.add(m.group(1))
    else:
        out.append(line)

missing = set(overrides) - seen
if missing:
    sys.exit(f"Override keys not found in starter {tag}: {sorted(missing)}")

with open(out_path, "w") as f:
    f.write(f"# Generated from Bicep starter {tag} example + {overrides_path}\n")
    f.write("\n".join(out) + "\n")
print(f"Wrote {out_path} ({len(overrides)} overrides applied, starter {tag})")
