import subprocess
import sys

STEPS = [
    ["-m", "src.build_database"],
    ["build_model_data.py"],
    ["train_model.py"],
    ["-m", "pytest", "-q"],
]

for args in STEPS:
    print("\n>>", " ".join(args))
    result = subprocess.run([sys.executable, *args])
    if result.returncode != 0:
        print("\nFAILED at:", " ".join(args))
        sys.exit(1)

print("\nAll steps passed.")