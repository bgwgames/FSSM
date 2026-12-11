import re
def remap(t, m):
    return re.sub(r'([A-D])\s*(and|&)\s*([A-D])',
                  lambda x: (m[x.group(1)] or x.group(1)) + " " + x.group(2) + " " + (m[x.group(3)] or x.group(3)), t)
m = {'A': 'C', 'B': 'A'}
print(remap('A and B only', m))
print(remap('Both A & B are correct', m))
print(remap('Both A and B - communicate through the closed door.', m))
print(remap('A DOT medical examiner certificate is valid for 2 years.', m))
print(remap('All responses are correct', m))