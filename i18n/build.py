from html.parser import HTMLParser
from html import unescape
import re
from pathlib import Path
class Scan(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=False);self.s=s;self.l=[0]+[m.end() for m in re.finditer('\n',s)];self.entries=[];self.skip=False;self.feed(s)
 def off(self): l,c=self.getpos();return self.l[l-1]+c
 def handle_starttag(self, tag, attrs):
  if tag in ('style','script'):self.skip=True
  raw=self.get_starttag_text(); start=self.off()
  for m in re.finditer(r'(?<![\w:-])(alt|aria-label|content)="([^"]+)"',raw):
   k,v=m.groups()
   if k!='content' or re.search(r'(?:name="description"|property="og:(?:title|description)")',raw):
    self.add(start+m.start(2),start+m.end(2),v,True)
 def handle_endtag(self,t):
  if t in ('style','script'):self.skip=False
 def handle_data(self,d):
  if self.skip:return
  start=self.off()
  # Include text split by HTML entities as a single visible run.
  if start>0 and self.s[start-1]==';' and re.search(r'&[\w#]+;$',self.s[max(0,start-18):start]):return
  end=self.s.find('<',start)
  if end<0:return
  chunk=self.s[start:end]; a=len(chunk)-len(chunk.lstrip());b=len(chunk.rstrip())
  if b>a:self.add(start+a,start+b,chunk[a:b],False)
 def add(self,a,b,v,attr):
  v=unescape(v)
  if re.search(r'[A-Za-zÀ-ÿ]',v) and v.strip() not in {'Serviam','App Store','Google Play','English','Español','Italiano','Latina','escriva.org','Paróquia São José'}:
   self.entries.append((a,b,v,attr))
ROOT = Path(__file__).resolve().parent.parent
BASE_URL = 'https://arthurlds.github.io/serviam-app/'
LANGUAGES = {
 'pt-BR': ('pt-br/', 'Português (Brasil)', 'Idioma'),
 'pt-PT': ('pt-pt/', 'Português (Portugal)', 'Idioma'),
 'en': ('', 'English', 'Language'),
 'es': ('es/', 'Español', 'Idioma'),
 'it': ('it/', 'Italiano', 'Lingua'),
 'la': ('la/', 'Latina', 'Lingua'),
 'sv': ('sv/', 'Svenska', 'Språk'),
}

APPEARANCE = {
 'pt-BR': ('Aparência', 'Sistema', 'Claro', 'Escuro'),
 'pt-PT': ('Aparência', 'Sistema', 'Claro', 'Escuro'),
 'en': ('Appearance', 'System', 'Light', 'Dark'),
 'es': ('Apariencia', 'Sistema', 'Claro', 'Oscuro'),
 'it': ('Aspetto', 'Sistema', 'Chiaro', 'Scuro'),
 'la': ('Species', 'Systema', 'Clara', 'Obscura'),
 'sv': ('Utseende', 'System', 'Ljust', 'Mörkt'),
}

def translate(source, language):
 if language == 'pt-BR':
  return source
 entries = Scan(source).entries
 rows = {}
 for line in (ROOT / 'i18n' / f'{language}.tsv').read_text().splitlines():
  index, value = line.split('\t', 1)
  if int(index) in rows or not value.strip():
   raise ValueError(f'{language}: duplicate or empty translation {index}')
  rows[int(index)] = value
 if rows.keys() != set(range(1, len(entries) + 1)):
  raise ValueError(f'{language}: translation keys do not match the source')
 from html import escape
 edits = [(a, b, escape(rows[i], quote=attr).replace('\xa0','&nbsp;'))
          for i,(a,b,_,attr) in enumerate(entries, 1)]
 for a,b,value in reversed(sorted(edits)):
  source = source[:a] + value + source[b:]
 return source

def page(source, language):
 path, label, selector_label = LANGUAGES[language]
 prefix = '../' if path else './'
 content = translate(source, language)
 content = content.replace('<html lang="pt-BR">', f'<html lang="{language}">')
 if path:
  content = content.replace('src="img/', 'src="../img/').replace('href="img/', 'href="../img/').replace('url(img/', 'url(../img/')
 content = content.replace('<meta property="og:url" content="'+BASE_URL+'">', '<meta property="og:url" content="'+BASE_URL+path+'">')
 links = [f'<link rel="canonical" href="{BASE_URL}{path}">']
 links += [f'<link rel="alternate" hreflang="{code}" href="{BASE_URL}{info[0]}">' for code,info in LANGUAGES.items()]
 links += [f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}">']
 if language == 'en':
  links += ['<script src="i18n/locale.js"></script>']
 links += [f'<script src="{prefix}i18n/theme.js"></script>']
 content = content.replace('<style>', '\n'.join(links) + '\n<style>', 1)
 content = content.replace('</style>', '''/* The locale switcher remains visible when the desktop navigation is hidden. */
.top .wrap{gap:clamp(8px,1.6vw,20px)}
.top .nav{gap:clamp(10px,1.4vw,20px)}
.lang-switch{position:relative;margin-left:auto;flex-shrink:0;font:600 13px/1.2 var(--sans)}
.top .btn{white-space:nowrap;margin-left:0}
.lang-switch summary{display:flex;align-items:center;cursor:pointer;padding:8px;gap:4px;border-radius:8px}
.lang-switch summary::-webkit-details-marker{display:none}
.lang-switch summary::after{content:"▾"}
.lang-switch ul{position:absolute;right:0;top:100%;z-index:2;min-width:174px;margin:6px 0 0;padding:5px;list-style:none;background:var(--surface);border:1px solid var(--rule);border-radius:12px;box-shadow:var(--shadow)}
.lang-switch a{display:block;padding:9px;border-radius:7px;text-decoration:none;white-space:nowrap}
.lang-switch a:hover,.lang-switch a[aria-current="page"]{background:var(--accent-soft)}
/* The embedded select gives a native, keyboard-accessible picker on desktop and mobile. */
.theme-control{position:relative;display:grid;place-items:center;flex:0 0 38px;height:38px;border-radius:9px;color:var(--ink);cursor:pointer}
.theme-control[hidden]{display:none}
.theme-control:hover,.theme-control:focus-within{background:var(--accent-soft)}
.theme-control:focus-within{outline:2px solid var(--accent);outline-offset:2px}
.theme-control select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer}
.theme-control .theme-moon{display:none}
:root[data-theme="dark"] .theme-sun{display:none}
:root[data-theme="dark"] .theme-moon{display:block}
@media(prefers-color-scheme:dark){
 :root:not([data-theme="light"]) .theme-sun{display:none}
 :root:not([data-theme="light"]) .theme-moon{display:block}
}
@media(max-width:1250px){.top .nav{display:none}}
@media(max-width:350px){.top .wrap .btn{display:none}}
@media(max-width:400px){.top .btn{padding:8px 10px;font-size:12px}.top .brand{gap:6px;font-size:20px}.lang-switch summary{padding:7px}}
</style>''')
 code = language.split('-')[0].upper()
 options = []
 for lk,(lp,ll,_) in LANGUAGES.items():
  href = prefix + lp if lp else prefix + '?lang=en'
  current = ' aria-current="page"' if lk == language else ''
  options.append(f'        <li><a href="{href}" lang="{lk}" hreflang="{lk}"{current}>{ll}</a></li>')
 selector = f'''    <details class="lang-switch">
      <summary aria-label="{selector_label}: {label}">{code}</summary>
      <ul>
{chr(10).join(options)}
      </ul>
    </details>
'''
 appearance_label,system,light,dark = APPEARANCE[language]
 theme = f'''    <label class="theme-control" hidden>
      <svg class="theme-sun" aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg>
      <svg class="theme-moon" aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M20.8 14.1A9 9 0 0 1 9.9 3.2 9 9 0 1 0 20.8 14.1Z"/></svg>
      <select id="appearance" aria-label="{appearance_label}">
        <option value="system">{system}</option>
        <option value="light">{light}</option>
        <option value="dark">{dark}</option>
      </select>
    </label>
'''
 content = content.replace('    <a class="btn" href="#baixar">', selector + theme + '    <a class="btn" href="#baixar">',1)
 return content

def build():
 source = (ROOT / 'i18n' / 'source.html').read_text()
 for language,(path,*_) in LANGUAGES.items():
  target = ROOT / path / 'index.html'
  target.parent.mkdir(parents=True,exist_ok=True)
  target.write_text(page(source, language))

if __name__ == '__main__':
 import sys
 if sys.argv[1:] == ['--list-source']:
  source = (ROOT / 'i18n' / 'source.html').read_text()
  for index, entry in enumerate(Scan(source).entries, 1):
   print(f'{index:03}\t{entry[2]}')
 elif not sys.argv[1:]:
  build()
 else:
  sys.exit('Usage: python3 i18n/build.py [--list-source]')
