#!/usr/bin/env python3
"""Turn the proofread mahadeva-sastri-1901.md into mahadeva-sastri-1901.json:

    {"source": ..., "verses": {"2.47": {"t": "...", "g": "2.47"}, ...}}

"g" is the group the translator rendered together (e.g. "1.20-22"); every
verse of a group carries the same text. Blocks still marked TODO or holding
⟦ ⟧ marks are left out and listed, so a half-proofread file can be built.
    python3 build_json.py            # writes the JSON, reports what is left
"""
import re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'mahadeva-sastri-1901.md'), encoding='utf-8').read()
out, left = {}, []
for label, body in re.findall(r'^## (\d+\.\d+(?:-\d+)?)\s*\n(.*?)(?=^## |^# |\Z)', src, re.M | re.S):
    text = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    text = re.sub(r'\s+', ' ', text).strip()
    if not text or 'TODO' in text or '⟦' in text:
        left.append(label); continue
    ch, vs = label.split('.')
    a, b = (vs.split('-') + [vs])[:2]
    for v in range(int(a), int(b) + 1):
        out['%s.%d' % (ch, v)] = {'t': text, 'g': label}
json.dump({'source': 'The Bhagavad-Gita with the commentary of Sri Sankaracharya, '
                     'tr. A. Mahadeva Sastri, 2nd ed., Mysore 1901 (public domain)',
           'verses': out}, open(os.path.join(HERE, 'mahadeva-sastri-1901.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('%d verses ready, %d blocks still to proofread' % (len(out), len(left)), file=sys.stderr)
if left: print(' '.join(left), file=sys.stderr)
