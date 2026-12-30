"""Refresh the architecture image inside project-pocs/downloads/*.docx with the draw.io diagram
and rename the old "Mermaid Architecture Diagram" heading. Text is otherwise unchanged.
Usage: python -I tools/site/update_docx.py
"""
import glob, os, re, struct, subprocess, tempfile, zipfile

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRAWIO = r"C:\Program Files\draw.io\draw.io.exe"
tmp = tempfile.mkdtemp()
for doc in sorted(glob.glob(os.path.join(R, "project-pocs", "downloads", "*.docx"))):
    num = os.path.basename(doc)[:2]
    src = glob.glob(os.path.join(R, "assets", "diagrams", f"project-{num}-*.drawio"))[0]
    png = os.path.join(tmp, f"{num}.png")
    subprocess.run([DRAWIO, "-x", "-f", "png", "-s", "2", "-b", "16", "-o", png, src],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=120)
    img = open(png, "rb").read()
    w, h = struct.unpack(">II", img[16:24])
    out = doc + ".new"
    with zipfile.ZipFile(doc) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/media/image1.png":
                data = img
            elif item.filename == "word/document.xml":
                t = data.decode("utf-8").replace("Mermaid Architecture Diagram", "Architecture Diagram")
                cx = 6096000; cy = int(cx * h / w)
                t = re.sub(r'cx="6096000" cy="\d+"', f'cx="{cx}" cy="{cy}"', t)
                data = t.encode("utf-8")
            zout.writestr(item, data)
    os.replace(out, doc)
    print("updated", os.path.basename(doc), f"{w}x{h}")
