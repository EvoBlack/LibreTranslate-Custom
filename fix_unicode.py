#!/usr/bin/env python
"""Fix all Unicode characters in Python files to ASCII equivalents."""
import os

files_to_fix = [
    'main.py',
    'libretranslate/init.py',
    'libretranslate/readiness.py',
    'libretranslate/main.py',
    'scripts/verify_models.py',
]

replacements = {
    '✓': '[OK]',
    '✗': '[ERROR]',
    '→': '->',
    '🔓': '[UNLOCKED]',
    '🚀': '[START]',
}

for filepath in files_to_fix:
    if not os.path.exists(filepath):
        print(f"Skipping {filepath} (not found)")
        continue
    
    print(f"Fixing {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    for old, new in replacements.items():
        if old in content:
            count = content.count(old)
            content = content.replace(old, new)
            print(f"  Replaced {count} instances with '{new}'")
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

print("\nDone! All Unicode characters replaced with ASCII equivalents.")

