"""tabify.py - put every rendered page into the tabbed shell.

Runs from render_all.sh after the renderers. Pages that already have the tab
bar (labs, ProgEx, home) are left alone, so running it twice is harmless.

    several cards on a page  -> one tab per card
    one card                 -> one tab per named section
    exam headers, short ones -> a single tab

A renderer run by hand writes its page without tabs; run this afterwards.
"""
import copy
import glob
import os
import re

from bs4 import BeautifulSoup, Comment, Tag

import render_lab_tabbed as T

REPO = os.path.dirname(os.path.abspath(__file__))

EXTRA_CSS = """.sx-panel .lc-card+.lc-card{margin-top:16px}
@media print{.sx-bar,.sx-back,.sx-botnav{display:none!important}
.sx-panel[hidden]{display:block!important}}
"""


SMALL_WORDS = {'a', 'an', 'and', 'the', 'to', 'of', 'or', 'on', 'in', 'by', 'that',
               '&'}


def classes(el):
    return el.get('class') or [] if isinstance(el, Tag) else []


def text_of(el):
    el = copy.copy(el)
    for icon in el.select('.material-symbols-outlined, svg'):
        icon.decompose()
    return ' '.join(el.get_text(' ').split())


def short(name):
    name = re.sub(r'^Section \d+:\s*', '', name)
    name = name.split(':')[0].strip()
    if len(name) > 24:
        words = name[:25].split(' ')[:-1]
        while words and words[-1].lower() in SMALL_WORDS:
            words.pop()
        name = ' '.join(words).rstrip(',')
    return name


def color_of(card):
    for c in classes(card):
        if c.startswith('lc-card--'):
            return c[len('lc-card--'):]
    return 'blue'


def inside(el):
    return ''.join(str(c) for c in el.contents if not isinstance(c, Comment))


def card_tabs(children):
    """One tab per card; anything between cards stays with the one before."""
    tabs, lead = [], ''
    for el in children:
        if 'lc-card' in classes(el):
            title = el.select_one('.lc-topper-title')
            name = 'Start' if not tabs else short(text_of(title)) if title else 'More'
            tabs.append([name, color_of(el), lead + str(el)])
            lead = ''
        elif tabs:
            tabs[-1][2] += str(el)
        else:
            lead += str(el)
    return tabs


def section_tabs(card):
    """One tab per named section of a single card."""
    topper = card.select_one('.lc-topper')
    panel = card.select_one('.lc-panel')
    word = card.select_one('.lc-course-badge__word')
    num = card.select_one('.lc-course-badge__num')
    parts = [['Start', None, '']]
    for child in panel.contents:
        label = None
        if 'lc-named-section' in classes(child):
            label = child.find(class_='lc-named-section__label', recursive=False)
        if label:
            parts.append([short(text_of(label)), text_of(label), str(child)])
        elif not isinstance(child, Comment):
            parts[-1][2] += str(child)
    if len(parts) > 1 and not parts[0][2].strip():
        parts.pop(0)
    color = color_of(card)
    tabs = []
    for i, (name, title, body) in enumerate(parts):
        if i == 0 or not (word and num):
            head = str(topper) if topper else ''
        else:
            head = (f'<div class="lc-topper">'
                    f'{T.header(word.decode_contents(), num.decode_contents(), title)}'
                    '</div>')
        tabs.append([name, color, f'<div class="lc-card lc-card--{color}">{head}'
                     f'<div class="lc-panel">{body}</div></div>'])
    return tabs


def with_nav(body, back, nxt):
    """Put Back and Next inside the card, where they sit on its background."""
    frag = BeautifulSoup(body, 'html.parser')
    panels = frag.select('.lc-panel')
    if not panels:
        return back + body + nxt
    panels[0].insert(0, BeautifulSoup(back, 'html.parser'))
    panels[-1].append(BeautifulSoup(nxt, 'html.parser'))
    return str(frag)


def shell(soup, tabs, has_nav):
    buttons, panels = '', ''
    ids = [f't{i + 1}-' + (re.sub(r'[^a-z0-9]+', '-', t[0].lower()).strip('-'))
           for i, t in enumerate(tabs)]
    for i, (name, color, body) in enumerate(tabs):
        tid = ids[i]
        buttons += (f'<a class="sx-tab sx-tab--path" role="tab" href="#{tid}" '
                    f'data-tab="{tid}" style="--tab:{T.ACCENT.get(color, T.ACCENT["blue"])}">'
                    f'{name}</a>')
        back = nxt = ''
        if i:
            back = (f'<a class="sx-back" href="#{ids[i - 1]}" data-tab="{ids[i - 1]}">'
                    f'&larr; Back: {tabs[i - 1][0]}</a>')
        if i < len(tabs) - 1:
            nxt = (f'<div class="sx-botnav"><a class="sx-next" href="#{ids[i + 1]}" '
                   f'data-tab="{ids[i + 1]}">Next: {tabs[i + 1][0]} &rarr;</a></div>')
        panels += (f'<section class="sx-panel" id="p-{tid}" data-tab="{tid}" hidden>'
                   f'{with_nav(body, back, nxt)}</section>')

    css = T.TEMPLATE.split('<style>', 1)[1].split('</style>', 1)[0] + EXTRA_CSS
    if has_nav:
        css += '.sx-bar{position:static}\n'
    frame = T.TEMPLATE.split('</style></head><body>', 1)[1]
    frame = (frame.replace('{{TABS}}', buttons).replace('{{DEFAULT}}', ids[0])
             .replace('<main class="sx-main">', '<main class="sx-main lc-wrapper">'))
    frame = frame.replace('{{PANELS}}', panels)
    scripts = ''.join(str(s) for s in soup.body.find_all('script'))
    frame = frame.replace('</body></html>', f'{scripts}\n</body></html>')
    head = soup.head.decode_contents()
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>{head}<style>{css}</style>\n'
            f'</head><body>{frame}\n')


def tabify(path):
    with open(path, encoding='utf-8') as fh:
        page = fh.read()
    if 'class="sx-bar"' in page:
        return False
    soup = BeautifulSoup(page, 'html.parser')
    wrap = soup.find(class_='lc-wrapper')
    if not (soup.head and soup.body and wrap):
        raise ValueError(f'{path}: no head, body or lc-wrapper')
    children = [c for c in wrap.contents
                if isinstance(c, Tag) and c.name != 'script']
    cards = [c for c in children if 'lc-card' in classes(c)]
    name = os.path.basename(path)
    if name.startswith('exam-header'):
        tabs = [['Exam', color_of(cards[0]), ''.join(str(c) for c in children)]]
    elif len(cards) > 1:
        tabs = card_tabs(children)
    else:
        tabs = []
        for el in children:
            if el is cards[0]:
                tabs += section_tabs(el)
            elif tabs:
                tabs[-1][2] += str(el)
    has_nav = any('nav.js' in (s.get('src') or '') for s in soup.find_all('script'))
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(shell(soup, tabs, has_nav))
    return True


def main():
    pages = sorted(glob.glob(os.path.join(REPO, 'pages', '**', '*.html'),
                             recursive=True))
    done = sum(tabify(p) for p in pages)
    print(f'tabify: {done} page(s) tabbed, {len(pages)} total')


if __name__ == '__main__':
    main()
