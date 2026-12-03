from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
from build import ROOT, LANGUAGES

class Page(HTMLParser):
 def __init__(self, html):
  super().__init__()
  self.html = html
  self.ids, self.anchors, self.assets, self.store_links = set(), set(), set(), []
  self.languages, self.alt_count = {}, 0
  self.lang = None
  self.feed(html)
 def handle_starttag(self, tag, attrs):
  a = dict(attrs)
  if 'id' in a:
   assert a['id'] not in self.ids, a['id']
   self.ids.add(a['id'])
  if tag == 'html': self.lang = a.get('lang')
  if tag == 'a':
   url = a.get('href','')
   if url.startswith('#'): self.anchors.add(url[1:])
   if url.startswith(('https://apps.apple.com','https://play.google.com')):
    assert a.get('aria-label')
    self.store_links.append(url)
   if 'hreflang' in a: self.languages[a['hreflang']] = url
  if tag == 'img':
   self.alt_count += 1
   assert a.get('alt')
   self.assets.add(a['src'])
  if tag == 'script' and a.get('src','').startswith('i18n/'):
   self.assets.add(a['src'])

source = Page((ROOT/'i18n/source.html').read_text())
for locale,(folder,*_) in LANGUAGES.items():
 path = ROOT/folder/'index.html'
 page = Page(path.read_text())
 assert page.lang == locale
 assert page.alt_count == source.alt_count
 assert page.store_links == source.store_links
 assert page.ids == source.ids | {'appearance'}
 assert all(f'<option value="{mode}">' in page.html for mode in ('system','light','dark'))
 assert (path.parent / ('../' if folder else './') / 'i18n/theme.js').is_file()
 assert page.anchors.issubset(page.ids)
 assert page.languages.keys() == LANGUAGES.keys()
 for asset in page.assets | set(re.findall(r'url\(([^)]*img/[^)]*)\)', page.html)):
  if not urlsplit(asset).scheme:
   assert (path.parent/asset).is_file(), (locale, asset)
 for code,href in page.languages.items():
  u = urlsplit(href)
  assert (path.parent/u.path/'index.html').resolve() == (ROOT/LANGUAGES[code][0]/'index.html').resolve()
 assert page.html.count('<details') == source.html.count('<details')+1
 assert ('src="i18n/locale.js"' in page.html) == (locale=='en')
 print(f'{locale}: links, assets, language selector, store buttons, accessibility descriptions and FAQ verified.')
