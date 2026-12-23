"""Part 2: RFM + Excel + MySQL. MySQL ke bina chalane ke liye: python run_part2.py --no-mysql"""
import importlib.util
import subprocess
import sys

needed = {"pandas": "pandas", "numpy": "numpy", "openpyxl": "openpyxl", "mysql": "mysql-connector-python"}
missing = [pkg for mod, pkg in needed.items() if importlib.util.find_spec(mod) is None]
if missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])

from src import excel_report, rfm
from src.config import PROCESSED

if not (PROCESSED / "ecommerce_clean.csv").exists():
    sys.exit("Pehle python run_part1.py chalayein.")

rfm.main()
excel_report.main()
if "--no-mysql" not in sys.argv:
    from src import load_mysql
    load_mysql.main()
print("PART 2 COMPLETE")
