"""从仓库根目录启动仅本机可访问的网页。"""
import os
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent / "Experiment2"
if __name__ == "__main__":
    work = Path(os.environ.get("LIBRARY_WORK", base)).resolve()
    work.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "streamlit", "run", str(base / "app.py"),
           "--server.address=127.0.0.1", "--server.port=8517",
           "--server.fileWatcherType=none", "--browser.gatherUsageStats=false",
           "--theme.base=light", "--theme.primaryColor=#5851cc",
           "--theme.backgroundColor=#f8f9fc", "--theme.secondaryBackgroundColor=#eff1f8",
           "--theme.textColor=#20233c", *sys.argv[1:]]
    raise SystemExit(subprocess.call(cmd, cwd=work))
