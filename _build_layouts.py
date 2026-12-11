import json, re
from pptx import Presentation
from pptx.util import Emu

prs = Presentation("Final Review 2026.pptx")
sw_in = Emu(prs.slide_width).inches
sh_in = Emu(prs.slide_height).inches
PX = 1280.0 / sw_in                      # design px per inch -> 1280-wide canvas
CANVAS_W = 1280
CANVAS_H = round(sh_in * PX)

def align_name(p):
    a = p.alignment
    if a is None:
        return "left"
    s = str(a)
    if "CENTER" in s: return "center"
    if "RIGHT" in s:  return "right"
    if "JUSTIFY" in s: return "justify"
    return "left"

layouts = []
for i, slide in enumerate(prs.slides, 1):
    items = []
    img_idx = 0
    for shape in slide.shapes:
        if shape.has_text_frame:
            paras = []
            for p in shape.text_frame.paragraphs:
                t = p.text
                if not t.strip():
                    continue
                size = None; bold = False; color = None
                for r in p.runs:
                    if size is None and r.font.size:
                        size = r.font.size.pt
                    if r.font.bold:
                        bold = True
                    if color is None:
                        try:
                            c = r.font.color
                            if c is not None and c.type is not None and c.rgb is not None:
                                color = str(c.rgb)
                        except Exception:
                            pass
                if size is None:
                    try:
                        if p.font and p.font.size:
                            size = p.font.size.pt
                    except Exception:
                        pass
                paras.append({"t": t, "s": size, "b": bool(bold),
                              "c": color, "a": align_name(p)})
            if not paras:
                continue
            fill = None
            try:
                f = shape.fill
                if f.type is not None and str(f.type).startswith("SOLID"):
                    fill = str(f.fore_color.rgb)
            except Exception:
                pass
            items.append({"t": "text",
                          "x": round(Emu(shape.left).inches * PX, 1),
                          "y": round(Emu(shape.top).inches * PX, 1),
                          "w": round(Emu(shape.width).inches * PX, 1),
                          "h": round(Emu(shape.height).inches * PX, 1),
                          "f": fill, "p": paras})
        if shape.shape_type == 13:
            items.append({"t": "img", "i": img_idx,
                          "x": round(Emu(shape.left).inches * PX, 1),
                          "y": round(Emu(shape.top).inches * PX, 1),
                          "w": round(Emu(shape.width).inches * PX, 1),
                          "h": round(Emu(shape.height).inches * PX, 1)})
            img_idx += 1
    layouts.append({"n": i, "w": CANVAS_W, "h": CANVAS_H, "items": items})

with open("_slide_layouts.json", "w", encoding="utf-8") as f:
    json.dump(layouts, f, ensure_ascii=False)

path = "index.html"
src = open(path, encoding="utf-8").read()
pat = re.compile(r"/\*__LAYOUTS_START__\*/.*?/\*__LAYOUTS_END__\*/", re.S)
block = ("/*__LAYOUTS_START__*/\nwindow.SLIDE_LAYOUTS = " +
         json.dumps(layouts, ensure_ascii=False, separators=(",", ":")) +
         ";\n/*__LAYOUTS_END__*/")
if not pat.search(src):
    raise SystemExit("layout markers missing in index.html")
src = pat.sub(lambda _: block, src, count=1)
open(path, "w", encoding="utf-8").write(src)

print("canvas:", CANVAS_W, "x", CANVAS_H)
for L in layouts:
    ti = sum(1 for it in L["items"] if it["t"] == "img")
    tt = sum(1 for it in L["items"] if it["t"] == "text")
    print("slide", L["n"], "text-shapes:", tt, "images:", ti)