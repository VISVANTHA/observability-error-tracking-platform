#!/usr/bin/env python3
"""Windows-friendly runner for cognitive-ast quality fixture."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent
print('Running cognitive-ast trigger fixture in', ROOT)
print('targets:', list((ROOT / 'fixtures').glob('*')))
print('RESULT: trigger scaffold executed for cognitive-ast')
