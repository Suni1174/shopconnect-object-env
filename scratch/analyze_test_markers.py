import pytest
import os
import inspect

# Let's inspect test_gemini_pilot.py, test_groq_pilot.py, test_ollama_pilot.py, test_openrouter_pilot.py
pilot_files = [
    'tests/test_gemini_pilot.py',
    'tests/test_groq_pilot.py',
    'tests/test_ollama_pilot.py',
    'tests/test_openrouter_pilot.py'
]

for pf in pilot_files:
    content = open(pf, 'r', encoding='utf-8').read()
    print(f"\n--- {pf} ---")
    lines = content.split('\n')
    skip_lines = [line.strip() for line in lines if 'skipif' in line or 'skip' in line or 'environ' in line]
    for sl in skip_lines[:5]:
        print(' ', sl)
