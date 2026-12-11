import base64, json, io, os, re
from PIL import Image

# ---------- compress deck images ----------
os.makedirs("_deck_opt", exist_ok=True)
MAX_SIDE = 1400
def compress(src):
    img = Image.open(src)
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        bg.paste(img, mask=img.split()[-1] if "A" in img.getbands() else None)
        img = bg.convert("RGB")
    else:
        img = img.convert("RGB")
    w, h = img.size
    if max(w, h) > MAX_SIDE:
        r = MAX_SIDE / max(w, h)
        img = img.resize((int(w * r), int(h * r)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=75, optimize=True)
    return buf.getvalue()

report = json.load(open("_deck_report.json", encoding="utf-8"))
slides = []
for s in report:
    texts = s.get("texts", [])
    imgs = []
    for im in s.get("images", []):
        f = im.get("file")
        if f and os.path.exists(f):
            blob = compress(f)
            ext = "jpeg"
            imgs.append("data:image/" + ext + ";base64," + base64.b64encode(blob).decode())
    slides.append({"n": s["slide"], "texts": texts, "imgs": imgs})

# ---------- embed PDFs ----------
pdf_files = {
    "d1": "Participant Handout Day 1.pdf",
    "d2": "Participant Handout Day 2.pdf",
    "d3": "Participant Handout Day 3.pdf",
    "d4": "Participant Handout Day 4.pdf",
}
pdfs = {}
for k, fn in pdf_files.items():
    b64 = base64.b64encode(open(fn, "rb").read()).decode()
    pdfs[k] = {"name": fn, "b64": b64}

data_js = "window.STUDY_DATA = " + json.dumps({"pdfs": pdfs, "slides": slides}, ensure_ascii=False) + ";\n"

# ---------- inject into index.html between markers ----------
html = open("index.html", encoding="utf-8").read()
start = html.index("/*__MATERIALS_START__*/") + len("/*__MATERIALS_START__*/")
end = html.index("/*__MATERIALS_END__*/")
html = html[:start] + "\n" + data_js + html[end:]
open("index.html", "w", encoding="utf-8").write(html)
print("index.html size MB:", round(os.path.getsize("index.html") / 1048576, 2))
print("slides:", len(slides), "images:", sum(len(s["imgs"]) for s in slides))