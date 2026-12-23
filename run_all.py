"""Poora project ek command mein. MySQL bhi chahiye to: python run_all.py --mysql"""
import importlib.util
import subprocess
import sys
from pathlib import Path

os_root = Path(__file__).resolve().parent
needed = ["pandas", "numpy", "matplotlib", "openpyxl", "mysql"]
if any(importlib.util.find_spec(m) is None for m in needed):
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(os_root / "requirements.txt")])


def run(*args):
    subprocess.check_call([sys.executable, *args], cwd=os_root)


run("run_part1.py")
run("run_part2.py", *([] if "--mysql" in sys.argv else ["--no-mysql"]))
run("-m", "src.insights")
print("\nPROJECT COMPLETE: reports/ folder dekhein. Power BI ke liye powerbi/BUILD_GUIDE.md")
