"""All example decks, after three small house-style passes (so every deck is written the same way)."""
import re
import decks_a, decks_b, decks_c, decks_d, tools_1, tools_2, tools_3, tools_4, tools_5
D = decks_a.D
BIG = 'big = ({width: 950, marginLeft: 60, marginTop: 30, marginBottom: 55, style: {fontSize: "18px"}})'

def check_ticks(text):
    """A live sentence becomes md`...`, so a backtick outside ${...} would end it early."""
    depth, i = 0, 0
    while i < len(text):
        if text.startswith('${', i): depth += 1; i += 2; continue
        c = text[i]
        if depth and c == '{': depth += 1
        elif depth and c == '}': depth -= 1
        elif c == '`' and depth == 0: raise ValueError('Backtick in a live sentence: ' + text[:120])
        i += 1

def live_sentences(q):
    """A paragraph that contains ${...} becomes an md`...` chunk: Pandoc would read two $ signs in one paragraph as LaTeX."""
    lines, out, fence, para, seen_yaml = q.split('\n'), [], False, [], 0
    def flush():
        if para and any('${' in l for l in para): check_ticks('\n'.join(para))
        if para:
            out.extend(['```{ojs}', 'md`' + '\n'.join(para) + '`', '```'] if any('${' in l for l in para) else para); para.clear()
    for l in lines:
        if l.strip() == '---' and seen_yaml < 2: seen_yaml += 1; flush(); out.append(l); continue
        if seen_yaml < 2: out.append(l); continue
        if l.startswith('```'): flush(); fence = not fence; out.append(l); continue
        if fence: out.append(l); continue
        if not l.strip() or l.startswith((':::', '#', '- ', '. . .')): flush(); out.append(l); continue
        para.append(l)
    flush(); return '\n'.join(out)

def big_plots(q):
    if 'Plot.plot' not in q: return q
    def rep(m):
        w, h, margins = m.group(1), m.group(2), m.group(3) or ''
        return '...big, ' + ('' if w == '950' else f'width: {w}, ') + f'height: {h}, ' + margins
    q = re.sub(r'width: (\d+), height: (\d+), ((?:margin\w+: \d+, )*)style: \{fontSize: "\d+px"\},', lambda m: rep(m).rstrip(), q)
    return q.replace('```{ojs}\n', '```{ojs}\n' + BIG + '\n', 1)

def add_fix(q):
    """Decks without the setup lines get the two lines that fix zoom and the menu name in Quarto 1.10 and older."""
    if decks_a.KIT in q or decks_a.FIX in q: return q
    end = q.index('\n---\n', 3) + 1
    head, body = q[:end], q[end:]
    if 'format: revealjs\n' in head: head = head.replace('format: revealjs\n', 'format:\n  revealjs:\n' + decks_a.FIX)
    elif 'format:\n  revealjs:\n' in head: head = head + decks_a.FIX
    else: raise ValueError('unknown header: ' + head)
    return head + body
for d in D:
    q = add_fix(d['qmd'].replace(decks_a.OLD_KIT, decks_a.KIT).replace(decks_a.PREV_KIT, decks_a.KIT))
    d['qmd'] = big_plots(live_sentences(q))
