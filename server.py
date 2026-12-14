#!/usr/bin/env python3
"""The dashboard (meetings/web/server.py). Kept here as a stable entry point: the installers,
existing background jobs and AI-app (MCP) settings start this file by path."""
import os
import runpy
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
runpy.run_module("meetings.web.server", run_name="__main__", alter_sys=True)
