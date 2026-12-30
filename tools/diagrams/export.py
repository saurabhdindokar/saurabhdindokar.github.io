"""Export assets/diagrams/*.drawio to SVG (fixed light theme) and PNG with draw.io desktop.

Usage: python -I tools/diagrams/export.py [--drawio "C:/Program Files/draw.io/draw.io.exe"] [--preview DIR] [name-filter]
- SVG: assets/diagrams/<name>.svg, light-dark() colours resolved to the light value, color-scheme: light.
- independent-0X diagrams are also copied to independent-projects/downloads/architecture/ as SVG + PNG (2x).
"""
import argparse, glob, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DIAG = os.path.join(REPO, "assets", "diagrams")
ARCH = os.path.join(REPO, "independent-projects", "downloads", "architecture")

ap = argparse.ArgumentParser()
ap.add_argument("--drawio", default=r"C:\Program Files\draw.io\draw.io.exe")
ap.add_argument("--preview", default="")
ap.add_argument("filter", nargs="?", default="")
a = ap.parse_args()

ARG = r"((?:[^(),]|\([^()]*\))+)"
LD = re.compile(r"light-dark\(\s*" + ARG + r"\s*,\s*" + ARG + r"\s*\)")

def run(*args):
    subprocess.run([a.drawio, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=120)

def fix_svg(path):
    t = open(path, encoding="utf-8").read()
    t = LD.sub(lambda m: m.group(1).strip(), t)
    t = t.replace("color-scheme: light dark;", "color-scheme: light;")
    if "color-scheme: light;" not in t:
        t = t.replace("<svg ", '<svg style="color-scheme: light; background: #FFFFFF;" ', 1)
    t = re.sub(r'\scontent="[^"]*"', "", t, count=1)  # drop embedded diagram copy if any
    open(path, "w", encoding="utf-8").write(t)
    w = re.search(r'width="(\d+)px"', t)
    return int(w.group(1)) if w else 0, t.count("light-dark(")

os.makedirs(ARCH, exist_ok=True)
for src in sorted(glob.glob(os.path.join(DIAG, "*.drawio"))):
    name = os.path.splitext(os.path.basename(src))[0]
    if a.filter and a.filter not in name:
        continue
    svg = os.path.join(DIAG, name + ".svg")
    run("-x", "-f", "svg", "-b", "16", "-o", svg, src)
    width, left = fix_svg(svg)
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        run("-x", "-f", "png", "-s", "1", "-b", "16", "-o", os.path.join(a.preview, name + ".png"), src)
    m = re.match(r"independent-(0\d-.+)$", name)
    if m:
        shutil.copyfile(svg, os.path.join(ARCH, m.group(1) + ".svg"))
        run("-x", "-f", "png", "-s", "2", "-b", "16", "-o", os.path.join(ARCH, m.group(1) + ".png"), src)
    flag = "  TOO WIDE" if width > 1200 else ""
    print(f"{name:52s} width {width:5d}px  light-dark left {left}{flag}")
