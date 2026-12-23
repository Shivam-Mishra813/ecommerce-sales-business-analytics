"""Part 1 ek click mein: data generate -> clean -> EDA."""
import importlib.util
import subprocess
import sys

# Library missing ho to automatically install kar do
missing = [p for p in ("pandas", "numpy", "matplotlib") if importlib.util.find_spec(p) is None]
if missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])

from src import generate_data, clean_data, eda

generate_data.main()
clean_data.main()
eda.main()
print("\nPART 1 COMPLETE. data/processed, reports aur images folder check karein.")
