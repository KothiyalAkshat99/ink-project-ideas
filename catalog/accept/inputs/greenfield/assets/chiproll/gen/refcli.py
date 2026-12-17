"""Runs gen/roll.py, to run the hidden checks against the reference (never shipped). REF_BUG picks a wrong variant, REF_S an earlier session."""
import os, runpy, sys
if 'REF_WARM' in os.environ: sys.exit(0)
sys.argv = [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roll.py')] + sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')
