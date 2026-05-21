import sys
import os
from pathlib import Path
import traceback

# Try multiple paths
paths = [
    Path("/Users/anish/Documents/Development/tribev2"),
    Path("../tribev2"),
    Path("./tribev2")
]

found = False
for p in paths:
    print(f"Checking {p.absolute()} ... exists: {p.exists()}")
    if p.exists():
        sys.path.insert(0, str(p.absolute()))
        found = True
        break

if not found:
    print("WARNING: No tribev2 directory found in expected locations.")

try:
    print("Attempting import tribev2...")
    import tribev2
    print(f"Import SUCCESS: {tribev2.__file__}")
    from tribev2 import TribeModel
    print("TribeModel IMPORT SUCCESS.")
except Exception as e:
    print("\n--- ERROR ---")
    traceback.print_exc()
    print("-------------\n")
