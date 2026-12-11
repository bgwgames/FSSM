import json, re

src = open("index.html", encoding="utf-8").read()
m = re.search(r"window\.STUDY_DATA\s*=\s*(\{.*\});\s*$", src, re.M)
slides = {s["n"]: s for s in json.loads(m.group(1))["slides"]}

for n in [19, 20, 23, 24]:
    print(f"--- SLIDE {n} ---")
    for i, t in enumerate(slides[n].get("texts", [])):
        print(f"  [{i}] {t!r}")

qs = []
for line in src.splitlines():
    line = line.strip()
    if line.startswith('{src:"deck"'):
        q = re.search(r'q:"((?:[^"\\]|\\.)*)"', line)
        opts_m = re.search(r'opts:\[(.*?)\],ans:', line)
        opts = re.findall(r'"((?:[^"\\]|\\.)*)"', opts_m.group(1))
        ans_m = re.search(r'ans:(\d+|\[[^\]]*\])', line)
        qs.append({"q": q.group(1), "opts": opts, "ans": json.loads(ans_m.group(1))})

print()
for q in qs:
    if any(k in q["q"] for k in ["DUI", "railroad", "4-way", "post-crash", "TRUE or FALSE", "True/False", "seatbelt"]):
        print(f"BANK q={q['q']!r}\n     opts={q['opts']!r}\n     ans={q['ans']}")