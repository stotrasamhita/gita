#!/usr/bin/env python3
"""Draft the verse translations of A. Mahadeva Sastri's Bhagavad-Gita
(2nd ed., Mysore 1901) from the archive.org OCR of two scans of it.

    python3 extract.py UC.hocr.html UM.hocr.html  > draft.md

UC = archive.org/details/bhagavadgitawith00maharich (University of California)
UM = archive.org/details/bhagavadgitwith00agoog     (University of Michigan, Google)
Both are public domain. hOCR from https://archive.org/download/ID/ID_hocr.html

Per verse it keeps the UC reading, marks words where the scans disagree as
⟦uc | um⟧ (picking one automatically only when the other is not a known word),
and links the UC scan page. Output is for proofreading; build_json.py turns the
proofread file into JSON.
"""
import re, sys, html, difflib, collections

IDS = ('bhagavadgitawith00maharich', 'bhagavadgitwith00agoog')
NV = [47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 35, 27, 20, 24, 28, 78]
ORD = 'FIRST SECOND THIRD FOURTH FIFTH SIXTH SEVENTH EIGHTH NINTH TENTH ELEVENTH TWELFTH THIRTEENTH FOURTEENTH FIFTEENTH SIXTEENTH SEVENTEENTH EIGHTEENTH'.split()
LINE = re.compile(r'<span class=.ocr_line[^>]*title="bbox (\d+) (\d+) (\d+) (\d+);[^"]*?x_size ([\d.]+)')
WORD = re.compile(r'<span class=.ocrx_word[^>]*>(.*?)</span>', re.S)
HEADER = re.compile(r'BHAGAVAD|GITA|\[\s*Dis|YOG|^\s*\S{1,4}\s*[-—–]\s*\S{1,4}\s*\]|DISCOURSE\.?\s*\d*\s*$', re.I)
CHAP = re.compile(r'^\s*(\w+)\s+DISCOURSE\.?\s*$')

def pages(path):
    """[(page index, [(x0, y0, size, text, paragraph no., x1)])]"""
    s = open(path, encoding='utf-8').read()
    out = []
    for pg in re.split(r'<div class=.ocr_page.', s)[1:]:
        idx = int(re.match(r'\s*id=.page_(\d+)', pg).group(1))
        lines = []
        for pn, par in enumerate(re.split(r'<p class=.ocr_par', pg)[1:]):
            for ln in re.split(r'(?=<span class=.ocr_line)', par):
                m = LINE.match(ln)
                if not m: continue
                t = html.unescape(re.sub(r'<[^>]+>', '', ' '.join(WORD.findall(ln))))
                t = re.sub(r'\s+', ' ', t).strip()
                if t: lines.append((int(m.group(1)), int(m.group(2)), float(m.group(5)), t, pn, int(m.group(3))))
        out.append((idx, lines))
    return out

def body(pgs):
    """Body-text lines in reading order, footnotes and running heads dropped:
    [(page index, text, starts_paragraph)]"""
    out = []
    for idx, L in pgs:
        if not L: continue
        sizes = sorted(l[2] for l in L)
        med = sizes[len(sizes) // 2]
        L = [l for l in L if l[2] >= 0.85 * med]
        if L and (HEADER.search(L[0][3]) or len(L[0][3]) < 6) and not CHAP.match(L[0][3]): L = L[1:]
        xs = sorted(l[0] for l in L)
        margin = xs[len(xs) // 2] if xs else 0
        gaps = sorted(L[i][1] - L[i - 1][1] for i in range(1, len(L))) or [60]
        step = gaps[len(gaps) // 2]
        ws = sorted(l[5] - l[0] for l in L)
        full = ws[int(len(ws) * 0.8)] if ws else 0
        for i, (x, y, sz, t, pn, x1) in enumerate(L):
            gap = y - L[i - 1][1] if i else 999
            px = L[i - 1][0] if i else 0
            out.append((idx, t, (x > margin + 0.6 * sz and x > px + 0.6 * sz) or gap > 1.2 * step,
                        x, sz, x1, x1 - x > full - 1.5 * sz))
    return out

START = re.compile(r'^(\d{1,2})(?:\s*[-—–]\s*(\d{1,2}))?\s*(?:[\.,]\s*|\s+(?=[A-Z"\'(]))(\S.*)$')

# OCR reads 1 as I, l, i or |, 9 as g and 8 as S (11 as II, 19 as ig)
NUMLIKE = re.compile(r'^[0-9Il|igS]{1,2}(?:\s*[-—–]\s*[0-9Il|igS]{1,2})?(?=\s*[\.,]\s)')
DIGITS = str.maketrans('Il|igS', '111198')

def verses(lines):
    """{(ch, v): (first, last, text, page)} matched in order through each chapter."""
    res = {}
    ch = 0; nxt = 1
    i = 0
    while i < len(lines):
        idx, t, par = lines[i][:3]
        m = CHAP.match(t)
        if m and m.group(1).upper() in ORD:
            ch = ORD.index(m.group(1).upper()) + 1; nxt = 1; i += 1; continue
        t = re.sub(r'^(\d) (\d)(?=[\.,])', r'\1\2', t)          # '1 7.'
        t = re.sub(r'^II (?=[A-Z])', '11. ', t)                   # 'II Howsoever'
        n = NUMLIKE.match(t)
        if n: t = n.group(0).translate(DIGITS) + t[n.end():]
        m = START.match(t)
        if ch and m and (par or int(m.group(1)) <= nxt + 2):
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            if nxt <= a <= nxt + 5 and a <= b <= min(a + 6, NV[ch - 1]):
                buf = [m.group(3)]; j = i + 1; cx = None; fx, rx = lines[i][3], lines[i][5]
                while j < len(lines):
                    L, sz = lines[j], lines[j][4]
                    if L[0] == lines[j - 1][0]:
                        if L[5] > rx + 0.6 * sz:
                            # wider than the verse block: commentary, unless
                            # it is the verse's last line with OCR noise after it
                            if re.search(r'[\.\?!]["\'”’)]*\s+\S{1,2}$', L[1]) and cx is not None \
                                    and abs(L[3] - cx) < 0.6 * sz:
                                buf.append(L[1]); j += 1
                            break
                        if L[3] > max(fx, cx or 0) + 0.6 * sz: break     # heading or indented paragraph
                        nm = START.match(L[1].lstrip('.,\'"‘ ').translate(DIGITS))
                        if nm and b < int(nm.group(1)) <= b + 2: break       # the next verse
                        if cx is not None and abs(L[3] - cx) > 0.6 * sz: break
                        if cx is None: cx = L[3]
                    else:
                        # page turn: go on only if the verse is unfinished
                        # and the new page starts with an inset line
                        if re.search(r'[\.\?!]["\'”’)]*$', buf[-1]): break
                        if L[6] and not re.search(r'[\w-]$', buf[-1]): break
                        cx, rx, fx = L[3], L[5], L[3] + sz
                    buf.append(lines[j][1]); j += 1
                text = ' '.join(buf)
                text = re.sub(r'(\w)[-¬]\s+([a-z])', r'\1\2', text)
                text = re.sub(r'(?<=[\w,;:\.\?!\'"])\s+(?:[\*\^†‡§]|\|\||t)(?=\s|$)', '', text)   # footnote marks
                text = re.sub(r'\s+', ' ', text).strip()
                for n in range(a, b + 1): res[(ch, n)] = (a, b, text, idx)
                nxt = b + 1; i = j; continue
        i += 1
    return res

def vocab(*texts):
    c = collections.Counter()
    for t in texts: c.update(w.lower() for w in re.findall(r"[A-Za-z']+", t))
    return c

def merge(a, b, V):
    wa, wb = a.split(), b.split(); out = []; flags = 0
    ops = difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes()
    # words only one scan has at the end are commentary it ran on into
    # one scan may stop early or run on into the commentary: at the end,
    # keep the shorter reading if it ends a sentence, else the longer
    if len(ops) > 1 and ops[-1][0] != 'equal':
        op, i1, i2, j1, j2 = ops[-1]
        sa, sb = wa[:i2], wb[:j2]
        if abs((i2 - i1) - (j2 - j1)) >= 3:
            short, a_short = (sa, True) if i2 - i1 < j2 - j1 else (sb, False)
            ends = short and re.search(r'[\.\?!]["\'”’)]*$', short[-1])
            keep_a = a_short if ends else not a_short
            ops = ops[:-1] + [('equal' if keep_a else 'take b', i1, i2, j1, j2)]
    clean = lambda w: re.sub(r'[^\w\']', '', w).lower()
    good = lambda ws: all(V[clean(w)] >= 3 and re.fullmatch(r"[\w'\-,.;:!?\"()]+", w) for w in ws if clean(w))
    for op, i1, i2, j1, j2 in ops:
        x, y = wa[i1:i2], wb[j1:j2]
        if op == 'equal': out += x; continue
        if op == 'take b': out += y; continue
        if good(x) and not good(y): out += x; continue
        if good(y) and not good(x) and y: out += y; continue
        out.append('⟦' + ' '.join(x) + ' | ' + ' '.join(y) + '⟧'); flags += 1
    return ' '.join(out), flags

def main(uc, um):
    A = verses(body(pages(uc))); B = verses(body(pages(um)))
    V = vocab(*(x[2] for x in A.values()), *(x[2] for x in B.values()))
    print('# Bhagavad-Gita, tr. A. Mahadeva Sastri (2nd ed., Mysore 1901): verse translations\n')
    print('Proofreading draft. One block per verse (grouped verses share a block).')
    print('`⟦a | b⟧` = the two scans read differently: keep the right one, delete the marks.')
    print('`⟦…?⟧` = the text may go on: check the scan.')
    print('`TODO` = not found automatically: copy it from the scan.')
    print('Scan links go to the UC copy; the Michigan copy is', IDS[1] + '.\n')
    stats = collections.Counter()
    for ch in range(1, 19):
        print('\n# Chapter %d\n' % ch)
        v = 1
        while v <= NV[ch - 1]:
            a, b = A.get((ch, v)), B.get((ch, v))
            x = a or b
            if not x:
                print('## %d.%d\n\nTODO\n' % (ch, v)); stats['missing'] += 1; v += 1; continue
            first, last = x[0], x[1]
            if a and b and (a[0], a[1]) == (b[0], b[1]):
                text, f = merge(a[2], b[2], V); stats['both'] += 1
                stats['flags'] += f
            else:
                text = x[2]; stats['one scan'] += 1
            src = IDS[0] if a else IDS[1]
            page = x[3]
            label = '%d.%d' % (ch, first) + ('-%d' % last if last > first else '')
            if not re.search(r'[\.\?!;:,—]["\'”’)⟧]*$', text):
                text += ' ⟦…?⟧'; stats['unfinished'] += 1
            print('## %s\n\n<!-- https://archive.org/details/%s/page/n%d -->\n\n%s\n' % (label, src, page, text))
            stats['verses'] += last - first + 1
            v = last + 1
    print(dict(stats), file=sys.stderr)

if __name__ == '__main__':
    main(*sys.argv[1:3])
