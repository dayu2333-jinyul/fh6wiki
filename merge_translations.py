#!/usr/bin/env python3
"""Merge api_translations.json + existing gen_lang.py TR into a new gen_lang.py."""
import json, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Read existing gen_lang.py to extract its TR dict
with open('gen_lang.py', 'r', encoding='utf-8') as f:
    old_code = f.read()

# Read API translations
with open('api_translations.json', 'r', encoding='utf-8') as f:
    api = json.load(f)

# Read en.json
with open('lang/en.json', 'r', encoding='utf-8') as f:
    en = json.load(f)

# Build complete TR dict
# First, we need to extract the old TR dict from gen_lang.py
# We can execute the TR dict portion to get the data
import ast, re

# Extract TR dict from old gen_lang.py using regex and exec
tr_match = re.search(r'^TR = (\{.*?\n\})', old_code, re.DOTALL | re.MULTILINE)
if tr_match:
    tr_text = tr_match.group(1)
    old_tr = eval(tr_text)
else:
    old_tr = {}

# Merge: old TR has priority (manually verified translations)
final_tr = {}
for key in en:
    final_tr[key] = {}

# Fill from API translations
api_langs = ['zh', 'ja', 'ko', 'de', 'es', 'fr', 'pt']
for lang in api_langs:
    if lang in api:
        for key, text in api[lang].items():
            if key not in final_tr:
                final_tr[key] = {}
            final_tr[key][lang] = text

# Override with old manual translations (higher quality)
for key, langs in old_tr.items():
    if key not in final_tr:
        final_tr[key] = {}
    final_tr[key].update(langs)

# Remove empty entries
final_tr = {k: v for k, v in final_tr.items() if v}

# Generate new gen_lang.py
lines = [
    '#!/usr/bin/env python3',
    '"""Generate 7 language JSON files from en.json with embedded translations."""',
    'import json, os',
    '',
    "os.chdir(os.path.dirname(os.path.abspath(__file__)))",
    '',
    "with open('lang/en.json', 'r', encoding='utf-8') as f:",
    '    en = json.load(f)',
    '',
    f'# Translations for {len(final_tr)} keys in 7 languages',
    '# Format: { key: { \'zh\': \'...\', \'ja\': \'...\', ... } }',
    'TR = {',
]

# Write TR dict in a compact but readable format
for key in sorted(final_tr.keys()):
    langs = final_tr[key]
    if not langs:
        continue
    lines.append(f'    "{key}": {{')
    for lang in ['zh', 'ja', 'ko', 'de', 'es', 'fr', 'pt']:
        if lang in langs:
            text = langs[lang].replace('\\', '\\\\').replace("'", "\\'")
            lines.append(f'        "{lang}": \'{text}\',')
    lines.append('    },')
lines.append('}')

lines += [
    '',
    '# Generate language files',
    "LANG_CODES = ['zh', 'ja', 'ko', 'de', 'es', 'fr', 'pt']",
    '',
    'for lang_code in LANG_CODES:',
    '    result = {}',
    '    for key, en_value in en.items():',
    '        if key in TR and lang_code in TR[key]:',
    '            result[key] = TR[key][lang_code]',
    '        else:',
    '            result[key] = en_value  # Fallback to English',
    '',
    "    out_path = f'lang/{lang_code}.json'",
    "    with open(out_path, 'w', encoding='utf-8') as f:",
    "        json.dump(result, f, ensure_ascii=False, indent=2)",
    "    translated = sum(1 for k in result if k in TR and lang_code in TR[k])",
    "    fallback = len(result) - translated",
    '    print(f"  {lang_code}: {translated} translated, {fallback} fallback to EN")',
    '',
    'print("Done! All 7 language files created.")',
]

with open('gen_lang.py', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')

lang_count = len(api_langs)
key_count = len(final_tr)
print(f"Merged: {key_count} keys × {lang_count} languages")
print(f"gen_lang.py written")
