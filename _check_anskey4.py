import re, json
src = open('index.html', encoding='utf-8').read()
exec(open('_check_anskey.py').read().split('ans_by_slide = {}')[0])
for q in qs:
    si = next((x for x in slide_info if x['q'] and overlap(x['q'], norm(q['q']))), None)
    if si and si['n'] in (16, 17, 18, 19, 20, 21):
        toks = [q['opts'][k] for k in (q['ans'] if isinstance(q['ans'], list) else [q['ans']])]
        print(si['n'], '|', q['q'][:70], '| correct:', toks)
        print('   slide opts:', si['opts'])
        print('   slide q:', si['q'][:120])