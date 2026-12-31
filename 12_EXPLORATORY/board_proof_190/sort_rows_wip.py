import re,json,sys
L=open('02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md').read().splitlines()
sec=None; head=None; out=[]
for i,l in enumerate(L,1):
    if i<109: continue
    if l.startswith('## Part III'): break
    if l.startswith('#'): sec=l.split()[1]; head=None; continue
    if not l.startswith('|'): head=None; continue
    c=[x.strip() for x in re.split(r'(?<!\\)\|',l.strip().strip('|'))]
    if head is None: head=c; continue
    if set(''.join(c))<=set('-: '): continue
    out.append(dict(line=i,sec=sec,id=c[0],head=head,c=c))
def status(r):
    for n,v in zip(r['head'],r['c']):
        if n.lower().startswith('status') or n.lower().startswith('verdict'): return v
    return None
for r in out: r['status']=status(r)
import collections
heads=collections.Counter((r['sec'],tuple(r['head']),len(r['c'])) for r in out)
for k,v in heads.items(): print(v,k)
pat=re.compile(r'park|not supported|closed|not_supported|no effect|ruled.out',re.I)
sel=[r for r in out if pat.search(r['status'] if r['status'] is not None else '|'.join(r['c']))]
print(len(out),len(sel))
json.dump(sel,open(sys.argv[1],'w'))
