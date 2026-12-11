import json, re

src = open("index.html", encoding="utf-8").read()
m = re.search(r"window\.STUDY_DATA\s*=\s*(\{.*\});\s*$", src, re.M)
slides = json.loads(m.group(1))["slides"]

qs = []
for line in src.splitlines():
    line = line.strip()
    if not line.startswith('{src:"deck"'):
        continue
    q = re.search(r'q:"((?:[^"\\]|\\.)*)"', line)
    opts_m = re.search(r'opts:\[(.*?)\],ans:', line)
    opts = re.findall(r'"((?:[^"\\]|\\.)*)"', opts_m.group(1))
    ans_m = re.search(r'ans:(\d+|\[[^\]]*\])', line)
    qs.append({"q": q.group(1), "opts": opts, "ans": json.loads(ans_m.group(1))})

def norm(s): return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def norm2(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def overlap(a, b):
    if not a or not b: return False
    if a in b or b in a: return True
    wa, wb = a.split(), b.split()
    if len(wa) < 4 or len(wb) < 4: return False
    sa = set(wa)
    hit = sum(1 for w in wb if w in sa)
    return hit / min(len(wa), len(wb)) >= 0.75

slide_info = []
for s in slides:
    n = s["n"]
    segs = []
    for i, t in enumerate(s.get("texts", [])):
        if n == 1 and i == 0: continue
        for line in t.split("\n"):
            for seg in re.split(r"(?=\b[A-E][.)]\s+)", line):
                trimmed = seg.strip()
                if not trimmed: continue
                is_opt = re.match(r"^([A-E])[.)]\s*(.*)$", trimmed)
                if is_opt: segs.append({"type": "opt", "L": is_opt.group(1), "text": is_opt.group(2)})
                elif re.match(r"^(true|false)$", trimmed, re.I): segs.append({"type": "tf", "text": trimmed.upper(), "stmt": ""})
                elif re.match(r"^\s*\d+[.)]", trimmed): segs.append({"type": "head", "text": trimmed})
                elif segs and segs[-1]["type"] == "opt" and re.match(r"^[a-z]", trimmed): segs[-1]["text"] += " " + trimmed
                else: segs.append({"type": "para", "text": trimmed})
    opts = {g["L"]: g["text"] for g in segs if g["type"] == "opt"}
    for i, g in enumerate(segs):
        if g["type"] == "tf":
            nxt = next((x for x in segs[i+1:] if x["type"] in ("para", "head")), None)
            g["stmt"] = re.sub(r"^\s*\d+[.)]\s*", "", nxt["text"]) if nxt else ""
    q_text = " ".join(re.sub(r"^\s*\d+[.)]\s*", "", g["text"]) for g in segs if g["type"] in ("head", "para"))
    slide_info.append({"n": n, "segs": segs, "opts": opts, "q": norm(q_text)})

ans_by_slide = {}
unmatched = []
for q in qs:
    si = next((x for x in slide_info if x["q"] and overlap(x["q"], norm(q["q"]))), None)
    if not si:
        unmatched.append(q["q"])
        continue
    a = ans_by_slide.setdefault(si["n"], {"letters": [], "stmt": [], "para": []})
    for k in (q["ans"] if isinstance(q["ans"], list) else [q["ans"]]):
        target = q["opts"][k]
        opt_hit = next((L for L in si["opts"] if
                        norm2(si["opts"][L]) == norm2(target)
                        or norm2(target) in norm2(si["opts"][L])
                        or norm2(si["opts"][L]) in norm2(target)), None)
        if opt_hit:
            if opt_hit not in a["letters"]: a["letters"].append(opt_hit)
            continue
        chip = next((g for g in si["segs"] if g["type"] == "tf" and g["stmt"] and overlap(norm(g["stmt"]), norm(q["q"]))), None)
        if chip:
            key = norm2(chip["stmt"])
            if key not in a["stmt"]: a["stmt"].append(key)
            continue
        a["para"].append(norm2(target))

for n in sorted(ans_by_slide):
    print(f"slide {n:>2}: letters={ans_by_slide[n]['letters']} stmt={len(ans_by_slide[n]['stmt'])} para={ans_by_slide[n]['para']}")
print(f"\nslides with green: {len(ans_by_slide)} / {len(slides)}")
print("unmatched bank questions:", len(unmatched))
for u in unmatched: print("  -", u[:80])