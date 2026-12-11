import json, re

src = open("index.html", encoding="utf-8").read()
m = re.search(r"window\.STUDY_DATA\s*=\s*(\{.*\});\s*$", src, re.M)
data = json.loads(m.group(1))
slides = {s["n"]: s for s in data["slides"]}

targets = [4, 5, 6, 11, 16, 17, 18, 19, 20, 23, 24]
for n in targets:
    s = slides[n]
    print(f"--- SLIDE {n} ---")
    for i, t in enumerate(s.get("texts", [])):
        print(f"  [text {i}] {t!r}")
    print(f"  imgs: {len(s.get('imgs', []))}")
print()
qs = []
for line in src.splitlines():
    line = line.strip()
    if line.startswith('{src:"deck"'):
        q = re.search(r'q:"((?:[^"\\]|\\.)*)"', line)
        opts_m = re.search(r'opts:\[(.*?)\],ans:', line)
        opts = re.findall(r'"((?:[^"\\]|\\.)*)"', opts_m.group(1))
        ans_m = re.search(r'ans:(\d+|\[[^\]]*\])', line)
        qs.append({"q": q.group(1), "opts": opts, "ans": json.loads(ans_m.group(1))})
for q in qs:
    if "Smith System" in q["q"] or "railroad" in q["q"] or "4-way" in q["q"] or "post-crash" in q["q"] or "DUI" in q["q"]:
        print(f"BANK: {q['q']!r} opts={q['opts']!r} ans={q['ans']}")