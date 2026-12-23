import json,re,random,collections
R=[q for i in(0,1,2) for q in json.load(open(f'/tmp/w/g/plans{i}.json'))];print(len(R))
c=collections.Counter();ex={}
def f(k,q):
    c[k]+=1;ex.setdefault(k,(q['m'],q['y'],q['mo'],q['d'],q['s'],q['x'],q['say'],q['care'][:40]))
for q in R:
    s=q['say'];L=q['list']
    if re.search('undefined|NaN|null',s+str(L)) or not s:f('bad',q)
    if 'stands out' in s and 'today, and no open one' not in s and any(re.search('likely deepest|likely collects|may collect',l[2]) for l in L):f('standsout-but-extra',q)
    if 'likely collects extra' in s and 'likely collects' not in L[0][2]:f('overconfident',q)
    if q['y']<2 and q['x']==3 and any(re.search('collects? extra|collect a little|left extra|left a little|likely deepest',l[2]) and re.search('black|extreme',l[1]) for l in L) and not q['care']:f('nocare',q)
    if q['y']==3 and not q['care']:f('nospring',q)
    if ' a east' in s:f('a east',q)
    lv=lambda n:5 if 'extreme' in n else 4 if 'double black' in n else 3
    m=re.match(r'Start at (.*?), .* Then head to (.*?), where',s)
    if m:
        c['two stops']+=1
        if lv(m[2])>lv(m[1]):f('harder second',q)
    if L and q['s']==2 and q['y']==0 and 'Best' in q['g'][0] and 'thinner' in L[0][2]:f('thin in best',q)
    if re.search(r'\. [a-z]',s):f('lowercase',q)
    if s.count('(')!=s.count(')'):f('paren',q)
    n=q['list'] and q['list'][0][0]
    if 'No runs' in s or not L:f('empty',q)
    c['small wind shift']+=any('small shift' in l[2] for l in L)
print(dict(c));[print(k,v) for k,v in ex.items()]
random.seed(4)
for q in random.sample(R,0):print(q['m'],q['y'],['N','NE','E','SE','S','SW','W','NW'][q['d']],q['s'],q['x'],'|',q['say'])
