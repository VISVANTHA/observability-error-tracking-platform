#!/usr/bin/env python3
"""Windows-friendly runner for coverage-py-beniget quality fixture."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent
print('Running coverage-py-beniget trigger fixture in', ROOT)
print('targets:', list((ROOT / 'fixtures').glob('*')))
print('RESULT: trigger scaffold executed for coverage-py-beniget')
