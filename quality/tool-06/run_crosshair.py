#!/usr/bin/env python3
"""Windows-friendly runner for crosshair quality fixture."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent
print('Running crosshair trigger fixture in', ROOT)
print('targets:', list((ROOT / 'fixtures').glob('*')))
print('RESULT: trigger scaffold executed for crosshair')
