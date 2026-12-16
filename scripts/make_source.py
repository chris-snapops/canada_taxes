#!/usr/bin/python3
"""Turn a downloaded web page or PDF into a simple local source copy.

The output is a minimal HTML file in docs/sources/ with:
  * only the readable content (headings, paragraphs, lists, tables, links)
  * a stable id and "#" anchor on every heading (PDFs get one per page: #page-N)
  * a footer with the original URL, collection date, author/publisher,
    and published / last-updated dates

Usage (HTML page):
  /usr/bin/python3 -I scripts/make_source.py \
    --input raw/fin-budget-2025/page.html \
    --url https://www.canada.ca/... \
    --out docs/sources/fin-budget-2025-overview.html

Usage (PDF, optionally a page range):
  /usr/bin/python3 -I scripts/make_source.py \
    --input raw/on-budget-2025/budget.pdf --first 1 --last 40 \
    --url https://budget.ontario.ca/... \
    --out docs/sources/on-budget-2025-ch1.html \
    --title "2025 Ontario Budget, Chapter 1" --publisher "Ontario Ministry of Finance"

Usage (hand-written excerpt fragment, for anything the converter mangles):
  /usr/bin/python3 -I scripts/make_source.py --fragment --input raw/x/excerpt.html ...

Metadata found in the page (dcterms.*, article:*, <time property="dateModified">)
is used automatically; any --author/--publisher/--published/--modified flag
overrides it. Anything still unknown is written as "Not stated".

Run with -I so nothing in the current directory is imported.
"""

import argparse
import datetime
import html
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'templates', 'source.html')

KEEP = {
  'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'li', 'table', 'thead',
  'tbody', 'tfoot', 'tr', 'th', 'td', 'caption', 'a', 'strong', 'b', 'em', 'i',
  'blockquote', 'br', 'hr', 'dl', 'dt', 'dd', 'sup', 'sub', 'abbr', 'code',
  'pre', 'figure', 'figcaption',
}
SKIP = {
  'script', 'style', 'noscript', 'nav', 'header', 'footer', 'aside', 'form',
  'svg', 'button', 'iframe', 'template', 'select', 'object', 'canvas', 'head',
}
SKIP_CLASSES = {
  'pagedetails', 'wb-share', 'gc-pft', 'gc-subway', 'wb-inv', 'skip-link',
  'breadcrumb', 'sr-only', 'visually-hidden',
}
VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'param', 'track'}
AUTOCLOSE = {'p': {'p'}, 'li': {'li'}, 'tr': {'tr', 'td', 'th'}, 'td': {'td', 'th'}, 'th': {'td', 'th'}, 'dt': {'dt', 'dd'}, 'dd': {'dt', 'dd'}}
KEEP_ATTRS = {'a': {'href'}, 'td': {'colspan', 'rowspan'}, 'th': {'colspan', 'rowspan', 'scope'}, 'abbr': {'title'}}


class Node:
  def __init__(self, tag, attrs=None):
    self.tag = tag
    self.attrs = attrs or {}
    self.children = []


class Cleaner(HTMLParser):
  """Builds a small tree of whitelisted elements and collects page metadata."""

  def __init__(self, base_url, main_only):
    super().__init__(convert_charrefs=True)
    self.base_url = base_url
    self.main_only = main_only
    self.root = Node('root')
    self.stack = [self.root]
    self.skip_depth = 0
    self.main_depth = 0
    self.raw_stack = []
    self.meta = {}
    self.title = ''
    self.in_title = False
    self.in_time_modified = False

  def handle_starttag(self, tag, attrs):
    a = dict(attrs)
    if tag == 'meta':
      key = (a.get('name') or a.get('property') or '').lower()
      if key and a.get('content'):
        self.meta.setdefault(key, a['content'].strip())
      return
    if tag == 'title':
      self.in_title = True
    if tag == 'time' and (a.get('property') == 'dateModified' or a.get('itemprop') == 'dateModified'):
      self.in_time_modified = True
    if tag in VOID:
      if self.skip_depth == 0 and self._in_scope() and tag in KEEP:
        self.stack[-1].children.append(Node(tag))
      return

    classes = set((a.get('class') or '').split())
    skipping = tag in SKIP or bool(classes & SKIP_CLASSES) or a.get('aria-hidden') == 'true'
    self.raw_stack.append((tag, skipping))
    if skipping:
      self.skip_depth += 1
    if tag == 'main':
      self.main_depth += 1
    if self.skip_depth or not self._in_scope() or tag not in KEEP:
      return

    closers = AUTOCLOSE.get(tag)
    if closers and self.stack[-1].tag in closers:
      self.stack.pop()
    kept = {}
    for k in KEEP_ATTRS.get(tag, ()):
      if a.get(k):
        kept[k] = a[k]
    if 'href' in kept:
      href = kept['href'].strip()
      if href.lower().startswith(('javascript:', 'mailto:', 'tel:')) or href.startswith('#'):
        kept.pop('href')
      else:
        kept['href'] = urljoin(self.base_url, href)
    node = Node(tag, kept)
    self.stack[-1].children.append(node)
    self.stack.append(node)

  def handle_endtag(self, tag):
    if tag == 'title':
      self.in_title = False
    if tag == 'time':
      self.in_time_modified = False
    if tag in VOID:
      return
    # Unwind the raw stack to keep skip/main counters right.
    for i in range(len(self.raw_stack) - 1, -1, -1):
      if self.raw_stack[i][0] == tag:
        for t, skipping in self.raw_stack[i:]:
          if skipping:
            self.skip_depth -= 1
          if t == 'main':
            self.main_depth -= 1
        del self.raw_stack[i:]
        break
    if tag in KEEP:
      for i in range(len(self.stack) - 1, 0, -1):
        if self.stack[i].tag == tag:
          del self.stack[i:]
          break

  def handle_data(self, data):
    if self.in_title:
      self.title += data
    if self.in_time_modified and data.strip():
      self.meta.setdefault('time:datemodified', data.strip())
    if self.skip_depth or not self._in_scope():
      return
    self.stack[-1].children.append(data)

  def _in_scope(self):
    return self.main_depth > 0 or not self.main_only


def text_of(node):
  if isinstance(node, str):
    return node
  if node.tag == 'br':
    return ' '
  return ''.join(text_of(c) for c in node.children)


def slugify(text):
  s = re.sub(r'[^\w\s-]', '', text.lower()).strip()
  s = re.sub(r'[\s_-]+', '-', s)
  return s[:60].strip('-') or 'section'


def prune(node):
  """Drop empty elements and collapse whitespace."""
  out = []
  for c in node.children:
    if isinstance(c, str):
      out.append(c)
      continue
    prune(c)
    if c.tag in ('br', 'hr', 'td', 'th') or text_of(c).strip():
      out.append(c)
  node.children = out


def serialize(node, ids, in_pre=False):
  if isinstance(node, str):
    s = html.escape(node, quote=False)
    return s if in_pre else re.sub(r'\s+', ' ', s)
  inner_pre = in_pre or node.tag == 'pre'
  inner = ''.join(serialize(c, ids, inner_pre) for c in node.children)
  if node.tag == 'root':
    return inner
  if node.tag in ('br', 'hr'):
    return '<%s>' % node.tag
  attrs = dict(node.attrs)
  if re.fullmatch(r'h[1-6]', node.tag):
    base = slugify(text_of(node))
    slug, n = base, 2
    while slug in ids:
      slug = '%s-%d' % (base, n)
      n += 1
    ids.add(slug)
    attrs = {'id': slug}
    inner = inner.strip()
  attr_s = ''.join(' %s="%s"' % (k, html.escape(v)) for k, v in attrs.items())
  block = node.tag not in ('a', 'strong', 'b', 'em', 'i', 'sup', 'sub', 'abbr', 'code')
  return ('<%s%s>%s</%s>' % (node.tag, attr_s, inner, node.tag)) + ('\n' if block else '')


def convert_html(raw, url, fragment):
  main_only = (not fragment) and re.search(r'<main[\s>]', raw, re.I) is not None
  p = Cleaner(url, main_only)
  p.feed(raw)
  prune(p.root)
  body = serialize(p.root, set())
  return body, p.title.strip(), p.meta


def convert_pdf(path, first, last):
  args = ['pdftotext', '-enc', 'UTF-8']
  if first:
    args += ['-f', str(first)]
  if last:
    args += ['-l', str(last)]
  text = subprocess.run(args + [path, '-'], check=True, capture_output=True).stdout.decode('utf-8', 'replace')
  pages = text.split('\f')
  start = first or 1
  parts = []
  for i, page in enumerate(pages):
    if not page.strip():
      continue
    n = start + i
    parts.append('<h2 id="page-%d">Page %d</h2>\n<pre>%s</pre>\n' % (n, n, html.escape(page.strip('\n'), quote=False)))
  info = subprocess.run(['pdfinfo', path], capture_output=True).stdout.decode('utf-8', 'replace')
  meta = {}
  for line in info.splitlines():
    k, _, v = line.partition(':')
    if v.strip():
      meta['pdf:' + k.strip().lower()] = v.strip()
  return ''.join(parts), meta.get('pdf:title', ''), meta


def pick(meta, *keys):
  for k in keys:
    if meta.get(k):
      return meta[k]
  return ''


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--input', required=True, help='downloaded .html or .pdf (keep it under raw/)')
  ap.add_argument('--url', required=True, help='original URL of the source')
  ap.add_argument('--out', required=True, help='output path, e.g. docs/sources/fin-budget-2025-overview.html')
  ap.add_argument('--title')
  ap.add_argument('--author', help='person or organisation that wrote it')
  ap.add_argument('--publisher', help='department / ministry that published it')
  ap.add_argument('--published', help='date first published (YYYY-MM-DD)')
  ap.add_argument('--modified', help='date last updated (YYYY-MM-DD)')
  ap.add_argument('--collected', default=datetime.date.today().isoformat(), help='date collected, default today')
  ap.add_argument('--licence', default='', help='e.g. "Open Government Licence - Canada"')
  ap.add_argument('--fragment', action='store_true', help='input is a hand-made HTML excerpt; keep all of it')
  ap.add_argument('--first', type=int, help='PDF: first page')
  ap.add_argument('--last', type=int, help='PDF: last page')
  ap.add_argument('--note', default='', help='optional note shown in the banner, e.g. "Excerpt: pages 1-40"')
  args = ap.parse_args()

  if args.input.lower().endswith('.pdf'):
    body, found_title, meta = convert_pdf(args.input, args.first, args.last)
    if (args.first or args.last) and not args.note:
      args.note = 'Excerpt: pages %s to %s of the PDF.' % (args.first or 1, args.last or 'end')
  else:
    with open(args.input, encoding='utf-8', errors='replace') as f:
      body, found_title, meta = convert_html(f.read(), args.url, args.fragment)

  title = args.title or pick(meta, 'dcterms.title', 'og:title') or found_title or 'Untitled source'
  author = args.author or pick(meta, 'author', 'dcterms.creator', 'article:author', 'pdf:author')
  publisher = args.publisher or pick(meta, 'dcterms.publisher', 'og:site_name')
  published = args.published or pick(meta, 'dcterms.issued', 'article:published_time')
  modified = args.modified or pick(meta, 'dcterms.modified', 'article:modified_time', 'time:datemodified')

  with open(TEMPLATE, encoding='utf-8') as f:
    tpl = f.read()
  e = lambda s: html.escape(s or 'Not stated')
  out = (tpl
    .replace('{{title}}', html.escape(title))
    .replace('{{url}}', html.escape(args.url))
    .replace('{{author}}', e(author))
    .replace('{{publisher}}', e(publisher))
    .replace('{{published}}', e(published))
    .replace('{{modified}}', e(modified))
    .replace('{{collected}}', html.escape(args.collected))
    .replace('{{licence}}', e(args.licence))
    .replace('{{note}}', (' ' + html.escape(args.note)) if args.note else '')
    .replace('{{body}}', body))
  os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
  with open(args.out, 'w', encoding='utf-8') as f:
    f.write(out)
  print('wrote %s (%d KB)' % (args.out, len(out) // 1024))
  print('  title:     %s' % title)
  print('  author:    %s' % (author or 'Not stated'))
  print('  publisher: %s' % (publisher or 'Not stated'))
  print('  published: %s' % (published or 'Not stated'))
  print('  modified:  %s' % (modified or 'Not stated'))
  ids = re.findall(r'<h[1-6] id="([^"]+)"', body)
  print('  %d heading anchors: %s' % (len(ids), ', '.join(ids[:12]) + (' ...' if len(ids) > 12 else '')))


if __name__ == '__main__':
  sys.exit(main())
