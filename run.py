#!/usr/bin/env python3
"""Run one of Meetings' scripts by name: python -X utf8 -I run.py enrich.py --missing

The background service, the work queue and the dashboard start every job this way (meetings/core/scripts.py has the
list of names). Run without arguments to list them.
"""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from meetings.core import scripts  # noqa: E402

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__ + "\nScripts:\n  " + "\n  ".join(sorted(scripts.SCRIPTS)))
    sys.exit(0 if len(sys.argv) >= 2 else 2)
try:
    module = scripts.module_for(sys.argv[1])
except KeyError:
    sys.exit(f"unknown script: {sys.argv[1]} (run.py --help lists them)")
sys.argv = [sys.argv[1], *sys.argv[2:]]
runpy.run_module(module, run_name="__main__", alter_sys=True)
