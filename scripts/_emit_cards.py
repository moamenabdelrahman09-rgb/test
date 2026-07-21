#!/usr/bin/env python3
"""Emit all recipe markdown from converter definitions by importing the main script pieces.
Run offline if shell returns: python _emit_cards.py
This file is a thin runner; main data lives in _convert_brk_lun_din.py
"""
import runpy
import sys
from pathlib import Path

p = Path(__file__).with_name("_convert_brk_lun_din.py")
sys.argv = [str(p)]
runpy.run_path(str(p), run_name="__main__")
