#!/usr/bin/env python3
"""Rebuilds every document template from the Terracotta tokens. Run it after a change in the core, then run build_skill.py.

    pip install python-docx python-pptx pypdf numpy pillow
    python3 templates/documents/build.py
"""
import pathlib, runpy, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for name in ("build_a4", "build_word", "build_powerpoint"):
    runpy.run_path(str(HERE / f"{name}.py"), run_name="__main__")
