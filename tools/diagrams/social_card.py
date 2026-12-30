"""Build the 1200x630 social card (assets/social/portfolio-2026.drawio) and export it to PNG with draw.io.
Usage: python -I tools/diagrams/social_card.py
"""
import base64, os, subprocess
from xml.sax.saxutils import quoteattr

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, "assets", "social", "portfolio-2026")
LOGOS = ["aws", "kubernetes", "docker", "terraform", "argo", "gitlab", "prometheus", "grafana", "mongodb", "renovate"]
cells = []
def cell(i, value, style, x, y, w, h):
    cells.append(f'<mxCell id="{i}" value={quoteattr(value)} style={quoteattr(style)} vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

cell("bg", "", "rounded=0;fillColor=#0b1120;strokeColor=none;", 0, 0, 1200, 630)
cell("bar", "", "rounded=0;fillColor=#5eead4;strokeColor=none;", 80, 110, 64, 6)
cell("eye", "PLATFORM ENGINEER AT KSB TECH · PUNE, INDIA", "text;html=0;fontColor=#5eead4;fontSize=22;fontStyle=1;align=left;verticalAlign=top;", 80, 136, 760, 34)
cell("name", "Saurabh Dindokar", "text;html=0;fontColor=#f8fafc;fontSize=76;fontStyle=1;align=left;verticalAlign=top;fontFamily=Helvetica;", 80, 180, 820, 100)
cell("lead", "I build cloud platforms that teams can trust: repeatable delivery, tested recovery and clear operations.",
     "text;html=0;whiteSpace=wrap;fontColor=#cbd5e1;fontSize=30;align=left;verticalAlign=top;", 80, 296, 700, 130)
cell("views", "DevOps · Platform · SRE · AIOps · Solution Architecture", "text;html=0;fontColor=#a9b6ca;fontSize=22;align=left;verticalAlign=top;", 80, 470, 760, 34)
cell("url", "saurabhdindokar.github.io", "text;html=0;fontColor=#5eead4;fontSize=22;fontStyle=1;align=left;verticalAlign=top;", 80, 520, 500, 34)
for k, name in enumerate(LOGOS):
    col, row = k % 2, k // 2
    x, y = 880 + col * 130, 80 + row * 98
    cell(f"c{k}", "", "ellipse;fillColor=#f8fafc;strokeColor=#5eead4;strokeWidth=3;", x, y, 84, 84)
    svg = open(os.path.join(R, "assets", "logos", name + ".svg"), "rb").read()
    data = base64.b64encode(svg).decode()
    cell(f"l{k}", "", f"shape=image;aspect=fixed;image=data:image/svg+xml,{data};", x + 20, y + 20, 44, 44)

xml = ('<mxfile><diagram name="social" id="social"><mxGraphModel dx="1200" dy="630" grid="0" page="1" pageWidth="1200" pageHeight="630">'
       '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
open(OUT + ".drawio", "w", encoding="utf-8").write(xml)
subprocess.run([r"C:\Program Files\draw.io\draw.io.exe", "-x", "-f", "png", "-b", "0", "-o", OUT + ".png", OUT + ".drawio"],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=120)
print("wrote", OUT + ".png")
