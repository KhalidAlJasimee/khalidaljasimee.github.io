"""Offline repository consistency audit; Python 3 standard library only."""
import json, re, sys, pathlib, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE="https://khalidaljasimee.github.io/"
errors=[]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.links=[]; self.canonical=[]; self.ids=set(); self.duplicate_ids=set(); self.ld=[]; self.inld=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for k in ("href","src"):
            if k in a: self.links.append(a[k])
        if tag=="link" and a.get("rel")=="canonical": self.canonical.append(a.get("href"))
        if "id" in a:
            if a["id"] in self.ids:self.duplicate_ids.add(a["id"])
            self.ids.add(a["id"])
        if tag=="script" and a.get("type")=="application/ld+json":self.inld=True; self.ld.append("")
    def handle_data(self,data):
        if self.inld:self.ld[-1]+=data
    def handle_endtag(self,tag):
        if tag=="script":self.inld=False
pages={}
for p in ROOT.rglob("*.html"):
    if ".git" in p.parts or p.name.startswith("google1dca"):continue
    q=Page();q.feed(p.read_text(encoding="utf-8"));pages[p.resolve()]=q
    if len(q.canonical)!=1:errors.append(f"{p.relative_to(ROOT)} canonical count {len(q.canonical)}")
    if q.duplicate_ids:errors.append(f"{p.relative_to(ROOT)} duplicate ids {q.duplicate_ids}")
    for ld in q.ld:
        try:json.loads(ld)
        except Exception as e:errors.append(f"{p}: JSON-LD {e}")
for p,q in pages.items():
    for h in q.links:
        u=urlparse(h)
        if u.scheme and not h.startswith(BASE):continue
        if h.startswith("//"):continue
        if h.startswith(BASE): target=ROOT/unquote(h[len(BASE):].split("#")[0].split("?")[0])
        elif u.path.startswith("/"):target=ROOT/unquote(u.path[1:])
        elif not u.path:target=p
        else:target=p.parent/unquote(u.path)
        if target.is_dir():target=target/"index.html"
        target=target.resolve()
        if not target.exists():errors.append(f"{p.relative_to(ROOT)} missing {h}")
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:errors.append(f"{p.relative_to(ROOT)} missing fragment {h}")
for pattern in ("*.json","*.jsonld"):
    for p in ROOT.rglob(pattern):
        if ".git" in p.parts:continue
        try:json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:errors.append(f"{p.relative_to(ROOT)}: {e}")
urls=[x.text for x in ET.parse(ROOT/"sitemap.xml").getroot().findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
if len(urls)!=len(set(urls)):errors.append("duplicate sitemap URL")
canon=[q.canonical[0] for q in pages.values() if len(q.canonical)==1]
if len(canon)!=len(set(canon)):errors.append("duplicate canonical URL")
if set(urls)!=set(canon):errors.append("sitemap/canonical mismatch: "+str(set(urls)^set(canon)))
E=json.loads((ROOT/"research-evidence.json").read_text())["records"]
P=json.loads((ROOT/"publications.json").read_text())["publications"]
I=json.loads((ROOT/"data/inference.json").read_text())["records"]
ids={e["id"] for e in E}
if len(ids)!=len(E):errors.append("duplicate finding IDs")
if not {i["evidence_id"] for i in I}<=ids:errors.append("unmatched inference IDs")
if not {e["publication_id"] for e in E}<={p["id"] for p in P}:errors.append("unmatched publication")
g=json.loads((ROOT/"data/graph.json").read_text())
nodes={n["id"] for n in g["nodes"]}
if len(nodes)!=len(g["nodes"]) or any(e["from"] not in nodes or e["to"] not in nodes for e in g["edges"]):errors.append("invalid graph identifiers")
print(f"{len(pages)} HTML pages, {len(urls)} sitemap URLs, {len(E)} findings, {len(I)} inference fields, {len(nodes)} graph nodes")
if errors:print("\n".join(errors));sys.exit(1)
print("Offline repository consistency audit passed")
