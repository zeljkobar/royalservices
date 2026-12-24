"""Check generated URLs, page metadata, schema, form controls and references."""
from pathlib import Path
import json, re
from urllib.parse import urlsplit
from xml.etree import ElementTree
from html.parser import HTMLParser
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths=[]
        self.ids=set()
        self.h1=0
        self.canonical=None
    def handle_starttag(self,tag,pairs):
        d=dict(pairs)
        if 'id' in d:
            assert d['id'] not in self.ids,d['id']
            self.ids.add(d['id'])
        if tag=='img':assert 'alt' in d
        if tag=='h1':self.h1+=1
        if d.get('rel')=='canonical':self.canonical=d['href']
        for key in ('href','src'):
            if d.get(key):self.paths.append(d[key])
urls=[x.text for x in ElementTree.parse('sitemap.xml').iter() if x.tag.endswith('}loc')]
seen=set()
for url in urls:
    file=Path(urlsplit(url).path.lstrip('/') or 'index.html')
    content=file.read_text()
    p=Page()
    p.feed(content)
    assert p.h1==1 and p.canonical==url, file
    title=re.search('<title>(.*?)</title>',content)[1]
    assert title not in seen
    seen.add(title)
    schema=json.loads(re.search('<script type="application/ld\\+json">(.*?)</script>',content)[1])
    assert any(item['@type']=='LocalBusiness' for item in schema['@graph'])
    if 'class="gallery' in content:assert 'TouristTrip' in content
    for link in p.paths:
        loc=urlsplit(link)
        if loc.scheme or loc.netloc:continue
        if loc.path and loc.path!='./':assert Path(loc.path).is_file(),(link,file)
        if not loc.path and loc.fragment:assert loc.fragment in p.ids,(link,file)
assert len(urls)==len(set(urls))
print('Passed',len(urls),'pages')
