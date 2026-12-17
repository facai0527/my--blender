"""Reopen the saved .blend with --disable-autoexec and run the independent checks."""
import runpy,sys
from pathlib import Path
for f in ['check','contact','fit','widths','detail']:
    runpy.run_path(str(Path(__file__).with_name(f+'.py')))
