import os, json
from pptx import Presentation
from pptx.util import Emu

prs = Presentation("Final Review 2026.pptx")
os.makedirs("_deck_media", exist_ok=True)
report = []
total_img_bytes = 0
for i, slide in enumerate(prs.slides, 1):
    texts = []
    imgs = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            t = "\n".join(p.text for p in shape.text_frame.paragraphs if p.text.strip())
            if t.strip():
                texts.append(t)
        if shape.shape_type == 13:  # picture
            try:
                img = shape.image
                ext = img.ext
                fn = f"_deck_media/s{i:02d}_{len(imgs)}.{ext}"
                with open(fn, "wb") as f:
                    f.write(img.blob)
                sz = len(img.blob)
                total_img_bytes += sz
                imgs.append({"file": fn, "bytes": sz,
                             "w": round(Emu(shape.width).inches, 2) if shape.width else 0,
                             "h": round(Emu(shape.height).inches, 2) if shape.height else 0})
            except Exception as e:
                imgs.append({"error": str(e)})
    report.append({"slide": i, "texts": texts, "images": imgs})

with open("_deck_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print("slides:", len(report))
print("total image bytes:", total_img_bytes)
for r in report:
    print(r["slide"], "imgs:", [(i.get("file"), i.get("bytes")) for i in r["images"]], "textlen:", sum(len(t) for t in r["texts"]))