#!/usr/bin/env python3
"""Exhaustion ledger: ancestor x strategy grid (see reference/exhaustion-ledger.md).

Rows: direct ancestors (Kekulé >= --min, default 16) that are not SAME aliases and lack a father or mother.
Cells: helper overrides from cells*.txt  >  log keyword hit 'x'  >  theory-only hit 't'  >  '·'.

    python3 -I tools/ledger.py [--recipe tools/ledger_recipe.json] [--osoby data/osoby.py]
        [--log data/research_log.md] [--theories data/teorie.md] [--cells 'pracovni/pom_*/cells*.txt']
        [--archive-section 'What is left'] [--out pracovni/] [--min 16]

Read-only on data/; writes ledger.md and ledger_v2.md into --out.
"""
import argparse, collections, glob, json, os, re, runpy, sys

REF = re.compile(r'(?:č\.|→) ?([0-9][0-9/–\-, ]*)')
CELL = re.compile(r'^č\. ?(\d+) (R\d+[a-z]?): ?(\+|−|-|n/a|A(?: \(FS-blocked\))?)')


def nums(s):
    """Kekulé numbers referenced as 'č. <n>', a range 'č. <a>–<b>', a list 'č. <a>/<b>, <c>' or '→ <n>'."""
    out = set()
    for m in REF.finditer(s):
        for part in re.split(r'[,/ ]+', m.group(1)):
            r = [x for x in re.split(r'[–\-]', part) if x]
            try:
                if len(r) == 2:
                    a, b = int(r[0]), r[1]
                    b = int(r[0][:len(r[0]) - len(b)] + b) if len(b) < len(r[0]) else int(b)  # short form: <a>–<last digits of b>
                    if 0 <= b - a < 40:
                        out.update(range(a, b + 1))
                elif r:
                    out.add(int(r[0]))
            except ValueError:
                pass
    return out


def load_people(path):
    ns = runpy.run_path(path)
    return ns['P'], dict(ns.get('SAME', {}))


def by_person(lines):
    d = collections.defaultdict(list)
    for l in lines:
        for n in nums(l):
            d[n].append(l.lower())
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--recipe', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ledger_recipe.json'))
    ap.add_argument('--osoby', default='data/osoby.py')
    ap.add_argument('--log', default='data/research_log.md')
    ap.add_argument('--theories', default='data/teorie.md')
    ap.add_argument('--cells', default='pracovni/pom_*/cells*.txt')
    ap.add_argument('--archive-section', default=None,
                    help='heading text in the theory file whose following ~4000 chars list archive-only č. numbers')
    ap.add_argument('--out', default='pracovni/')
    ap.add_argument('--min', type=int, default=16)
    a = ap.parse_args(argv)

    recipe = json.load(open(a.recipe, encoding='utf-8'))
    P, SAME = load_people(a.osoby)
    log_rows = [l for l in open(a.log, encoding='utf-8') if re.match(r'\| \d+ \|', l)]
    th = open(a.theories, encoding='utf-8').read() if os.path.exists(a.theories) else ''
    t_rows = [l for l in th.split('\n') if re.search(r'\bN\d{2,4}', l)]
    LOG, TH = by_person(log_rows), by_person(t_rows)
    arch = set()
    if a.archive_section and a.archive_section in th:
        arch = nums(th[th.find(a.archive_section):][:4000])

    cells = {}
    for f in sorted(glob.glob(a.cells)):
        if '.orig' in f:
            continue
        for line in open(f, encoding='utf-8'):
            m = CELL.match(line.strip())
            if m:
                cells[(int(m.group(1)), m.group(2))] = m.group(3).replace('-', '−')
                if m.group(3) == 'A' or m.group(3).startswith('A ('):
                    pass

    open_rows = [n for n in sorted(P) if n >= a.min and n not in SAME
                 and not (2 * n in P and 2 * n + 1 in P)]

    def row(n, cols):
        L = ' '.join(LOG.get(n, []))
        T = ' '.join(TH.get(n, []) + TH.get(2 * n, []) + TH.get(2 * n + 1, []))
        out = []
        for c in cols:
            v = cells.get((n, c['id']))
            if v is None:
                k = c['kind']
                if k == 'keyword':
                    v = 'x' if re.search(c['rx'], L) else ('t' if re.search(c['rx'], T) else '·')
                elif k == 'tree':
                    v = '✓' if re.search(c['rx'], L + T) else '·'
                else:
                    v = '·'
            out.append(v)
        return out

    os.makedirs(a.out, exist_ok=True)
    for key, fname in (('v1', 'ledger.md'), ('v2', 'ledger_v2.md')):
        cols = recipe[key]
        open_cnt = collections.Counter()
        lines = ['| č. | Name | Arch. | ' + ' | '.join(c['id'] for c in cols) + ' |',
                 '|' + '---|' * (3 + len(cols))]
        for n in open_rows:
            r = row(n, cols)
            for c, v in zip(cols, r):
                if v in ('·', 't'):
                    open_cnt[c['id']] += 1
            name = str(P[n].get('n', '')).replace('|', '/')
            lines.append(f"| {n} | {name} | {'A' if n in arch else ''} | " + ' | '.join(r) + ' |')
        open_line = 'Open (· or t) per column: ' + ', '.join(f"{c['id']} {open_cnt[c['id']]}" for c in cols)
        with open(os.path.join(a.out, fname), 'w', encoding='utf-8') as fh:
            fh.write(f'<!-- generated by tools/ledger.py – a starting map, not a verdict -->\n{open_line}\n\n')
            fh.write('\n'.join(lines) + '\n')
        print(f'{fname}: {len(open_rows)} rows. {open_line}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
