#!/usr/bin/env python3
"""Case-library lint (audit Dec 11 2026). Run from the repo root: python3 cases/lint_cases.py
Checks: frontmatter, sections, pattern labels vs rule-card evidence, forecaster coverage per region,
scorecard rows, orphans, season context, and evidence counts ([case:N ...] lists exactly N ids).
Prints one line per case with issues and exits 1 on any issue not in KNOWN (runs on every push:
.github/workflows/lint.yml). Add a flag to KNOWN only when it's a real gap we accept."""
import re,glob,os,collections,sys
KNOWN={('utah-2024-01-12','no Evan in call table')}  # Evan's posts for that week never found
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
cases=sorted(glob.glob('cases/*/*.md')); cases=[c for c in cases if not os.path.basename(c).startswith(('_','BACKLOG','HOW','AUDIT','lint'))]
pb={p:open(p).read() for p in glob.glob('playbook/**/*.md',recursive=True)}
allpb='\n'.join(pb.values())
SECT=['## Setup','## Phases','## How the call evolved','## What happened','## Ski verdict','## Chaser verdict','## Lessons']
FC={'utah':[('Evan',r'Evan'),('Jim',r'Jim|Steenburgh'),('NWS SLC',r'NWS SLC|AFDSLC')],
    'jackson':[('OpenSnow (Alan/Sam)',r'Alan|Sam Collentine|Sam\b'),('NWS RIW',r'RIW|AFDRIW|Riverton')],
    'colorado':[('Joel/Sam',r'Joel|Sam'),('Seth',r'Seth'),('NWS BOU/GJT',r'BOU|GJT|AFDBOU|AFDGJT')]}
cards={}  # pattern -> case ids cited in evidence
full={}
for m in re.finditer(r'## (P\d) —(.*?)(?=\n## P\d|\Z)',pb['playbook/patterns.md'],re.S):
    body='\n'.join(l.split('**Against:**')[0] for l in m.group(2).split('\n') if not l.startswith('**Against:**'))
    full[m.group(1)]=set(re.findall(r'(?:utah|jackson|colorado)-\d{4}-\d{2}-\d{2}',body))
    ev=re.search(r'\*\*Evidence:\*\*[^\n]*',m.group(2))
    cards[m.group(1)]=set(re.findall(r'(?:utah|jackson|colorado)-\d{4}-\d{2}-\d{2}',ev.group(0))) if ev else set()
sc={n:open(f'playbook/forecasters/{f}').read() for n,f in [('Evan','evan-thayer.md'),('Jim','jim-steenburgh.md'),('Alan','alan-smith.md'),('Sam','sam-collentine.md'),('Joel','joel-gratz.md'),('Seth','seth-linden.md'),('NWS','nws-offices.md')]}
issues=collections.defaultdict(list)
for c in cases:
    t=open(c).read(); cid=os.path.basename(c)[:-3]; reg=cid.split('-')[0]
    fm=t.split('---')[1] if t.startswith('---') else ''
    idm=re.search(r'^id:\s*(\S+)',fm,re.M)
    if not idm or idm.group(1)!=cid: issues[cid].append('id mismatch')
    for k in ['region','sites','dates','patterns','sources_read']:
        if not re.search(rf'^{k}:',fm,re.M): issues[cid].append(f'missing {k}')
    pats=re.findall(r'P\d',(re.search(r'^patterns:(.*)$',fm,re.M) or ['',''])[1]) if re.search(r'^patterns:',fm,re.M) else []
    for s in SECT:
        if s not in t and s.replace('## How the call evolved','## How the call') not in t: issues[cid].append(f'no section {s[3:]}')
    for name,rx in FC.get(reg,[]):
        sec=t.split('## How the call evolved')[1].split('## What happened')[0] if '## How the call evolved' in t else t
        if not re.search(rx,sec): issues[cid].append(f'no {name} in call table')
    for p in pats:
        if p in full and cid not in full[p]: issues[cid].append(f'lists {p} but the {p} card never cites it')
    for p,ids in cards.items():
        if cid in ids and p not in pats: issues[cid].append(f'in {p} evidence but patterns field lacks it')
    if cid not in allpb: issues[cid].append('ORPHAN: not cited anywhere in playbook')
    # scorecard rows for forecasters named in the call table
    calls=t.split('## How the call evolved')[1].split('## What happened')[0] if '## How the call evolved' in t else ''
    calls='\n'.join(l for l in calls.split('\n') if not re.search(r'no forecast post|not found|not yet read',l,re.I))
    for n,rx in [('Evan',r'Evan'),('Jim',r'Jim Steenburgh'),('Alan',r'Alan Smith'),('Joel',r'Joel Gratz'),('Seth',r'Seth Linden'),('Sam',r'Sam Collentine'),('NWS',r'NWS')]:
        if re.search(rx,calls) and cid not in sc[n]: issues[cid].append(f'{n} called it but no scorecard row')
    if not re.search(r'season',fm,re.I) and 'note:' not in fm and 'yours' not in fm: issues[cid].append('no season context in note')
# evidence counts across the playbook
for f,txt in sorted(pb.items()):
    for m in re.finditer(r'\[(case|contradicted):\s*(\d+)\s+([^\]]*)\]',txt):
        ids=re.findall(r'(?:utah|jackson|colorado)-\d{4}-\d{2}-\d{2}',m.group(3))
        if ids and len(ids)!=int(m.group(2)):
            issues[f].append(f'[{m.group(1)}:{m.group(2)}] lists {len(ids)} ids: {m.group(3)[:60]}')
new=0
for cid in sorted(issues):
    flags=[i for i in issues[cid] if (cid,i) not in KNOWN]
    known=[i for i in issues[cid] if (cid,i) in KNOWN]
    new+=len(flags)
    print(cid, '|', '; '.join(flags + [k+' (known)' for k in known]))
print('cases:',len(cases),'with issues:',len(issues),'new:',new)
sys.exit(1 if new else 0)
