#!/usr/bin/env python3
"""Builds the installable Claude skill from this repository.

Run it after any change to Terracotta, then commit the result:
    python3 build_skill.py

It refreshes two things:
  plugins/terracotta/   the plugin that .claude-plugin/marketplace.json lists
  dist/terracotta.zip   the same skill as one file, for "Upload plugin" in Claude
"""
import json, shutil, subprocess, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLUGIN = ROOT / "plugins" / "terracotta"
SKILL = PLUGIN / "skills" / "terracotta"
OUT = ROOT / "dist" / "terracotta.zip"
# Source material, packaging and the documentation site: not needed to use the skill.
SKIP = {"uploads", "site", "plugins", "dist", ".claude-plugin", "build_skill.py", ".gitignore"}
LIMIT = 30 * 1024 * 1024  # Claude's limit for an unzipped skill

# Only files that git tracks, so ignored internal notes can never be packaged.
tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"],
                         check=True, capture_output=True).stdout.decode().split("\0")
files = sorted(f for f in tracked if f and Path(f).parts[0] not in SKIP
               and not f.endswith(".zip") and (ROOT / f).is_file())

shutil.rmtree(SKILL, ignore_errors=True)
for f in files:
    (SKILL / f).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / f, SKILL / f)

manifest = PLUGIN / ".claude-plugin" / "plugin.json"
manifest.parent.mkdir(parents=True, exist_ok=True)
manifest.write_text(json.dumps({
    "name": "terracotta",
    "description": "The Eatable Adventures design system: colours, Rubik type, charts, maps, decks and tone of voice.",
    "author": {"name": "Eatable Adventures"},
    "homepage": "https://github.com/Eatable-Adventures/terracotta",
}, indent=2) + "\n")

size = sum((SKILL / f).stat().st_size for f in files)
if size > LIMIT:
    raise SystemExit(f"The skill is {size / 1048576:.1f} MB unzipped. Claude accepts up to 30 MB.")
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        info = zipfile.ZipInfo(f"terracotta/{f}", (2026, 1, 1, 0, 0, 0))  # fixed date: same input, same file
        info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
        z.writestr(info, (SKILL / f).read_bytes())
print(f"{len(files)} files, {size / 1048576:.1f} MB unzipped, {OUT.stat().st_size / 1048576:.1f} MB zipped")
