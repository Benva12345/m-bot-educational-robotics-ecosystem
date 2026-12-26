#!/usr/bin/env python3
"""Rev 2: all interference checks are in sim.py (kept so the old command still works)."""
import os, runpy
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sim.py'), run_name='__main__')
