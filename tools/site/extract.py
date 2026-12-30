"""One-time extraction of existing page content into content.json (keeps the owner's original wording).
Usage: python -I tools/site/extract.py <repo>
"""
import html, json, os, re, sys
from html.parser import HTMLParser

R = sys.argv[1]
KEEP = {"p", "ul", "ol", "li", "strong", "em", "b", "i", "code", "pre", "h3", "h4", "br", "a", "table", "thead", "tbody", "tr", "th", "td"}
DROP_CONTENT = {"script", "style", "nav", "aside", "svg", "button", "figure"}


class Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_CONTENT:
            self.skip += 1
            return
        if self.skip:
            return
        a = dict(attrs)
        if tag == "span" and "timeline-list" in a.get("class", ""):
            return
        if tag in KEEP:
            if tag == "a" and a.get("href"):
                self.out.append(f'<a href="{html.escape(a["href"])}">')
            elif tag != "a":
                self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in DROP_CONTENT:
            self.skip = max(0, self.skip - 1)
            return
        if not self.skip and tag in KEEP and tag != "br":
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data, quote=False))


def clean(fragment):
    c = Clean()
    c.feed(fragment)
    s = "".join(c.out)
    s = re.sub(r"<li>\s*(\d+)\s*<p>", "<li><p>", s)          # timeline numbers
    s = re.sub(r"<(p|li|strong)>\s*</\1>", "", s)
    s = re.sub(r"[ \t]*\n[ \t]*\n+", "\n", s)
    return s.strip()


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def meta(t, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, t)
    return html.unescape(m.group(1)) if m else ""


def project_page(path):
    t = open(os.path.join(R, path), encoding="utf-8").read()
    body = re.search(r"<body.*?</body>", t, re.S).group(0)
    d = {"path": path, "title": html.unescape(re.search(r"<title>(.*?)</title>", t).group(1)).split(" | ")[0],
         "description": meta(t, "description"),
         "h1": text(re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1)),
         "eyebrow": text((re.search(r'<p class="eyebrow">(.*?)</p>', body, re.S) or re.search("()", "")).group(1)),
         "meta": [[text(b), text(v)] for b, v in re.findall(r'<div class="meta"><b>(.*?)</b>(.*?)</div>', body, re.S)],
         "downloads": re.findall(r'href="(downloads/[^"]+)"', body),
         "sections": []}
    for m in re.finditer(r'<section[^>]*id="([^"]+)"[^>]*>(.*?)</section>', body, re.S):
        sid, inner = m.group(1), m.group(2)
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", inner, re.S)
        tags = [text(x) for x in re.findall(r'<span class="tag">(.*?)</span>', inner)]
        inner_wo = re.sub(r'<div class="section-heading">.*?</div>', "", inner, flags=re.S)
        inner_wo = re.sub(r"<h2[^>]*>.*?</h2>", "", inner_wo, flags=re.S)
        inner_wo = re.sub(r'<div class="tags">.*?</div>', "", inner_wo, flags=re.S)
        inner_wo = re.sub(r'<div class="diagram-shell">.*?</figure></div>', "", inner_wo, flags=re.S)
        code = re.search(r"<pre[^>]*>(?:<code>)?(.*?)(?:</code>)?</pre>", inner_wo, re.S)
        d["sections"].append({"id": sid, "title": text(h2.group(1)) if h2 else sid, "tags": tags,
                              "html": clean(inner_wo), "code": html.unescape(code.group(1)) if code else ""})
    return d


def h2_doc(path):
    """Pages organised by h2 blocks (pocs roadmap, farmer buddy, presentation)."""
    t = open(os.path.join(R, path), encoding="utf-8").read()
    body = re.search(r"<body.*?</body>", t, re.S).group(0)
    body = re.sub(r"<(header|footer|nav|script)[^>]*>.*?</\1>", "", body, flags=re.S)
    parts = re.split(r"(<h2[^>]*>.*?</h2>)", body, flags=re.S)
    intro = clean(re.sub(r"<h1[^>]*>.*?</h1>", "", parts[0], flags=re.S))
    blocks = []
    for i in range(1, len(parts), 2):
        blocks.append({"title": text(parts[i]), "html": clean(parts[i + 1])})
    return {"path": path, "title": html.unescape(re.search(r"<title>(.*?)</title>", t).group(1)).split(" | ")[0],
            "description": meta(t, "description"), "h1": text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)),
            "intro": intro, "blocks": blocks}


out = {"professional": [], "independent": []}
for f in sorted(os.listdir(os.path.join(R, "project-pocs"))):
    if re.match(r"0\d-.*\.html$", f):
        out["professional"].append(project_page("project-pocs/" + f))
for f in sorted(os.listdir(os.path.join(R, "independent-projects"))):
    if re.match(r"0\d-.*\.html$", f):
        out["independent"].append(project_page("independent-projects/" + f))
out["pocs"] = h2_doc("pocs/index.html")
out["farmer"] = h2_doc("personal-projects/farmer-buddy/index.html")
out["presentation"] = h2_doc("presentations/aws-devops-portfolio-presentation.html")
# card summaries + tags from the home page
home = open(os.path.join(R, "index.html"), encoding="utf-8").read()
out["cards"] = {}
for m in re.finditer(r'<article class="project-card reveal">(.*?)</article>', home, re.S):
    c = m.group(1)
    href = re.search(r'href="([^"]+\.html)"', c)
    if href:
        out["cards"][href.group(1)] = {"num": text(re.search(r'<span class="num">(.*?)</span>', c).group(1)),
                                       "title": text(re.search(r"<h3>(.*?)</h3>", c).group(1)),
                                       "sub": text(re.search(r'<div class="sub">(.*?)</div>', c).group(1)),
                                       "summary": text(re.search(r"<p>(.*?)</p>", c, re.S).group(1)),
                                       "tags": [text(x) for x in re.findall(r'<span class="tag">(.*?)</span>', c)]}
os.makedirs(os.path.join(R, "tools", "site"), exist_ok=True)
with open(os.path.join(R, "tools", "site", "content.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
for k in ("professional", "independent"):
    for p in out[k]:
        print(k[:4], p["path"].split("/")[-1][:40], "|", ",".join(s["id"] for s in p["sections"]))
print("pocs blocks", len(out["pocs"]["blocks"]), "farmer blocks", len(out["farmer"]["blocks"]), "pres", len(out["presentation"]["blocks"]), "cards", len(out["cards"]))
