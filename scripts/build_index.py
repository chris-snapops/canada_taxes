#!/usr/bin/python3
"""Rebuild the generated parts of the site.

  * docs/index.html: the table of contents between <!-- pages:start --> and
    <!-- pages:end -->, built from <meta> tags in docs/pages/*.html
    (title, description, page:section, page:order).
  * docs/sources/index.html: the full source list, built from the
    source:* <meta> tags that make_source.py writes into docs/sources/*.html.
  * the topics sidebar on the contents page, the source list and every
    summary page, between <!-- sidebar:start --> and <!-- sidebar:end -->
    (page:nav gives the short label, page:icon the icon). Source copies keep
    their plain top bar, since they are shown inside hover previews.
  * previous / next links at the end of every summary page, between
    <!-- pagenav:start --> and <!-- pagenav:end --> (added before </body>
    if the markers are missing), in contents-page order.
  * a ?v=<hash> on every link to assets/style.css and assets/refs.js, so a
    browser never mixes new pages with an old cached stylesheet or script.

Run after adding or changing any page or source, and after build_trends.py
(which rewrites trends.html from its template with an empty sidebar):
  /usr/bin/python3 -I scripts/build_index.py
"""

import glob
import hashlib
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')


def read_meta(path):
  with open(path, encoding='utf-8') as f:
    head = f.read(8000)
  meta = {}
  for name, content in re.findall(r'<meta name="([^"]+)" content="([^"]*)"', head):
    meta[name] = html.unescape(content)
  m = re.search(r'<title>(.*?)</title>', head, re.S)
  meta['title'] = html.unescape(m.group(1).strip()) if m else os.path.basename(path)
  return meta


# Sidebar icons: Lucide (https://lucide.dev, ISC license) inner SVG markup.
# A page picks one with <meta name="page:icon" content="...">.
ICONS = {
  'home': '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  'book-open': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
  'file-text': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
  'receipt': '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/>',
  'pie-chart': '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
  'trending-up': '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
  'landmark': '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
  'arrow-right-left': '<path d="m16 3 4 4-4 4"/><path d="M20 7H4"/><path d="m8 21-4-4 4-4"/><path d="M4 17h16"/>',
  'building': '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
  'heart-pulse': '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>',
  'graduation-cap': '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
  'percent': '<line x1="19" x2="5" y1="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
  'train': '<path d="M8 3.1V7a4 4 0 0 0 8 0V3.1"/><path d="m9 15-1-1"/><path d="m15 15 1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3"/><path d="m16 19 2 3"/>',
  'scale': '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
  'shield-check': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
  'siren': '<path d="M7 18v-6a5 5 0 1 1 10 0v6"/><path d="M5 21a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-1a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2z"/><path d="M21 12h1"/><path d="M18.5 4.5 18 5"/><path d="M2 12h1"/><path d="M12 2v1"/><path d="m4.929 4.929.707.707"/><path d="M12 12v6"/>',
  'brain': '<path d="M12 18V5"/><path d="M15 13a4.17 4.17 0 0 1-3-4 4.17 4.17 0 0 1-3 4"/><path d="M17.707 6.294A3 3 0 1 0 12 5a3 3 0 1 0-5.707 1.294"/><path d="M17.996 5.125a4 4 0 0 1 2.526 5.77"/><path d="M18 18a4 4 0 0 0 2-7.465"/><path d="M19.967 17.482a4 4 0 1 1-7.967.517 4 4 0 1 1-7.967-.517"/><path d="M6 18a4 4 0 0 1-2-7.465"/><path d="M6.004 5.125a4 4 0 0 0-2.526 5.77"/>',
  'chart-column': '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
  'panel-left': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/>',
  'menu': '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>',
  'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
}

SIDEBAR_RE = re.compile(r'<!-- sidebar:start[^>]*-->\n.*?<!-- sidebar:end -->', re.S)
SIDEBAR_START = '<!-- sidebar:start (generated by scripts/build_index.py) -->\n'
# Pages written before the sidebar have the old top bar instead of the markers.
OLD_NAV_RE = re.compile(r'<nav class="site">.*?</nav>')


def icon(name, cls='nav-icon'):
  return ('<svg class="%s" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
          'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>') % (
            cls, ICONS.get(name, ICONS['file-text']))


def slugify(text):
  return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def list_pages():
  """Summary pages as (section, order, meta, filename), sorted as on the contents page."""
  pages = []
  for path in glob.glob(os.path.join(DOCS, 'pages', '*.html')):
    m = read_meta(path)
    try:
      order = int(m.get('page:order', '100'))
    except ValueError:
      order = 100
    pages.append((m.get('page:section', 'Other'), order, m, os.path.basename(path)))
  first = {}
  for section, order, _, _ in pages:
    first[section] = min(order, first.get(section, order))
  pages.sort(key=lambda p: (first[p[0]], p[0], p[1], p[3]))
  return pages


def sidebar_html(pages, prefix, active):
  """The topics sidebar for one page. prefix leads from that page to docs/;
  active is the docs-relative path of that page (e.g. 'pages/trends.html')."""
  def item(href, label, icon_name, full=None):
    cur = ' active" aria-current="page' if href == active else ''
    return '<a class="nav-item%s" href="%s%s" title="%s">%s<span>%s</span></a>\n' % (
      cur, prefix, href, html.escape(full or label), icon(icon_name), html.escape(label))

  out = SIDEBAR_START
  # Applies the saved collapsed state before the sidebar draws, so it does not jump.
  out += "<script>try{if(localStorage.getItem('sidebarCollapsed')==='1')document.documentElement.classList.add('sidebar-collapsed')}catch(e){}</script>\n"
  out += '<button class="sidebar-open" type="button" aria-label="Show topics" aria-controls="sidebar" aria-expanded="false">%s<span>Topics</span></button>\n' % icon('menu')
  out += '<nav class="sidebar" id="sidebar" aria-label="Topics">\n'
  out += '<div class="sidebar-top">\n'
  out += '<a class="sidebar-title" href="%sindex.html" title="Where Canadian and Ontario tax money goes"><span>Where tax money goes</span></a>\n' % prefix
  out += '<button class="sidebar-close" type="button" aria-label="Hide topics">%s</button>\n' % icon('x')
  out += '</div>\n<div class="sidebar-items">\n'
  out += item('index.html', 'Contents', 'home')
  current = None
  for section, _, m, name in pages:
    if section != current:
      out += '<div class="nav-section-head" id="nav-%s"><span>%s</span></div>\n' % (slugify(section), html.escape(section))
      current = section
    out += item('pages/' + name, m.get('page:nav') or m['title'], m.get('page:icon', 'file-text'), m['title'])
  out += '<div class="nav-divider"></div>\n'
  out += item('sources/index.html', 'All sources', 'book-open')
  out += '</div>\n<div class="sidebar-bottom">\n'
  out += '<button class="nav-item sidebar-collapse" type="button" title="Collapse sidebar" aria-label="Collapse sidebar">%s<span>Collapse</span></button>\n' % icon('panel-left')
  out += '</div>\n</nav>\n<div class="sidebar-backdrop" hidden></div>\n'
  out += '<!-- sidebar:end -->'
  return out


def inject_sidebar(path, pages, prefix, active):
  with open(path, encoding='utf-8') as f:
    text = f.read()
  block = sidebar_html(pages, prefix, active)
  if SIDEBAR_RE.search(text):
    new = SIDEBAR_RE.sub(lambda _: block, text, count=1)
  elif OLD_NAV_RE.search(text):
    new = OLD_NAV_RE.sub(lambda _: block, text, count=1)
  else:
    raise SystemExit('no sidebar markers or top bar in %s' % path)
  if new != text:
    with open(path, 'w', encoding='utf-8') as f:
      f.write(new)


def build_sidebars(pages):
  inject_sidebar(os.path.join(DOCS, 'index.html'), pages, '', 'index.html')
  inject_sidebar(os.path.join(DOCS, 'sources', 'index.html'), pages, '../', 'sources/index.html')
  for _, _, _, name in pages:
    inject_sidebar(os.path.join(DOCS, 'pages', name), pages, '../', 'pages/' + name)


def build_contents(pages):
  if not pages:
    out = '<p><em>No summary pages yet. Research is being planned.</em></p>\n'
  else:
    out, current = '', None
    for section, _, m, name in pages:
      if section != current:
        if current is not None:
          out += '</ul>\n'
        out += '<h3 id="%s">%s</h3>\n<ul>\n' % (slugify(section), html.escape(section))
        current = section
      desc = m.get('description', '')
      out += '<li><a href="pages/%s">%s</a>%s</li>\n' % (name, html.escape(m['title']), (': ' + html.escape(desc)) if desc else '')
    out += '</ul>\n'

  index = os.path.join(DOCS, 'index.html')
  with open(index, encoding='utf-8') as f:
    text = f.read()
  text = re.sub(r'(<!-- pages:start -->\n).*?(<!-- pages:end -->)', lambda mm: mm.group(1) + out + mm.group(2), text, flags=re.S)
  with open(index, 'w', encoding='utf-8') as f:
    f.write(text)
  return len(pages)


def cited_on(pages):
  """Map source file name -> list of (title, nav label, page file) citing it, in page order."""
  out = {}
  for _, _, m, name in pages:
    with open(os.path.join(DOCS, 'pages', name), encoding='utf-8') as f:
      text = f.read()
    for src in sorted(set(re.findall(r'href="\.\./sources/([^"#]+\.html)', text))):
      out.setdefault(src, []).append((m['title'], m.get('page:nav') or m['title'], name))
  return out


def build_sources(pages):
  cites = cited_on(pages)
  entries = []
  for path in glob.glob(os.path.join(DOCS, 'sources', '*.html')):
    name = os.path.basename(path)
    if name == 'index.html':
      continue
    m = read_meta(path)
    title = re.sub(r'\s*\(local copy\)$', '', m['title'])
    entries.append((m.get('source:publisher', ''), title.lower(), name, title, m))
  entries.sort()
  rows = []
  for publisher, _, name, title, m in entries:
    used = ', '.join('<a href="../pages/%s" title="%s">%s</a>' % (pg, html.escape(t), html.escape(label))
                     for t, label, pg in cites.get(name, [])) or '<span class="nil">not cited</span>'
    rows.append(
      '<tr><td><a href="%s">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><a href="%s">original</a></td></tr>\n' % (
        name, html.escape(title), html.escape(publisher), used,
        html.escape(m.get('source:modified', '')), html.escape(m.get('source:collected', '')),
        html.escape(m.get('source:url', ''))))
  body = ''.join(rows) or '<tr><td colspan="6"><em>No sources collected yet.</em></td></tr>\n'
  page = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>All sources</title>
<link rel="stylesheet" href="../assets/style.css">
<link rel="icon" href="../assets/favicon.ico">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<script src="../assets/refs.js" defer></script>
</head>
<body>
<!-- sidebar:start -->
<!-- sidebar:end -->
<h1 id="all-sources">All sources</h1>
<p>Local, simplified copies of every source cited on this site, grouped by publisher. "Cited on" lists the pages that use each one. Each copy's footer links to the original and records when it was collected.</p>
<table>
<thead><tr><th>Source</th><th>Publisher</th><th>Cited on</th><th>Last updated</th><th>Collected</th><th>Link</th></tr></thead>
<tbody>
%s</tbody>
</table>
</body>
</html>
''' % body
  with open(os.path.join(DOCS, 'sources', 'index.html'), 'w', encoding='utf-8') as f:
    f.write(page)
  return len(rows)


PAGENAV_RE = re.compile(r'<!-- pagenav:start[^>]*-->\n.*?<!-- pagenav:end -->\n?', re.S)


def build_pagenav(pages):
  """Previous / next links at the end of each summary page, in contents order."""
  for i, (_, _, m, name) in enumerate(pages):
    links = ''
    if i > 0:
      pm, pn = pages[i - 1][2], pages[i - 1][3]
      links += '<a class="prev" href="%s"><small>Previous</small>%s</a>\n' % (pn, html.escape(pm['title']))
    else:
      links += '<a class="prev" href="../index.html"><small>Back to</small>Contents</a>\n'
    if i + 1 < len(pages):
      nm, nn = pages[i + 1][2], pages[i + 1][3]
      links += '<a class="next" href="%s"><small>Next</small>%s</a>\n' % (nn, html.escape(nm['title']))
    else:
      links += '<a class="next" href="../sources/index.html"><small>Next</small>All sources</a>\n'
    block = ('<!-- pagenav:start (generated by scripts/build_index.py) -->\n'
             '<nav class="page-nav" aria-label="Previous and next page">\n%s</nav>\n<!-- pagenav:end -->\n') % links
    path = os.path.join(DOCS, 'pages', name)
    with open(path, encoding='utf-8') as f:
      text = f.read()
    if PAGENAV_RE.search(text):
      new = PAGENAV_RE.sub(lambda _: block, text, count=1)
    else:
      new = text.replace('</body>', block + '</body>', 1)
    if new != text:
      with open(path, 'w', encoding='utf-8') as f:
        f.write(new)


ASSET_RE = re.compile(r'(assets/(style\.css|refs\.js))(\?v=[0-9a-f]+)?"')


def stamp_assets():
  """Add ?v=<content hash> to stylesheet and script links in every docs page."""
  ver = {}
  for a in ('style.css', 'refs.js'):
    with open(os.path.join(DOCS, 'assets', a), 'rb') as f:
      ver[a] = hashlib.sha256(f.read()).hexdigest()[:10]
  n = 0
  for path in glob.glob(os.path.join(DOCS, '**', '*.html'), recursive=True):
    with open(path, encoding='utf-8') as f:
      text = f.read()
    new = ASSET_RE.sub(lambda mm: '%s?v=%s"' % (mm.group(1), ver[mm.group(2)]), text)
    if new != text:
      with open(path, 'w', encoding='utf-8') as f:
        f.write(new)
      n += 1
  return n


if __name__ == '__main__':
  pages = list_pages()
  n_pages = build_contents(pages)
  n_sources = build_sources(pages)
  build_sidebars(pages)
  build_pagenav(pages)
  n_stamped = stamp_assets()
  print('contents: %d pages, sources: %d, asset links updated in %d files' % (n_pages, n_sources, n_stamped))
