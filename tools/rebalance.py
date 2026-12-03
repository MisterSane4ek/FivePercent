"""Reproducibly calibrate the tracked source files to exactly 16 KiB each."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
SIZE=16384
marker='FivePercent byte calibration: intentional comment padding; excluded from runtime.'
for m in json.loads((ROOT/'tools/manifest.json').read_text()):
    p=ROOT/'src'/m['file']; t=p.read_text(); lines=t.splitlines(keepends=True)
    cut=next((i for i,l in enumerate(lines) if marker in l),len(lines));t=''.join(lines[:cut]).rstrip()+'\n'
    lang=m['language']
    if lang=='HTML':start,end='<!--','-->'
    elif lang=='CSS':start,end='/*','*/'
    elif lang=='Lua':start,end='--',''
    elif lang in ('Python','Ruby','Shell','Perl','Assembly','PowerShell'):start,end='#',''
    else:start,end='//',''
    t+=start+' '+marker+' '+end+'\n'
    target=SIZE-sum(q.stat().st_size for q in (ROOT/"native").rglob("*.cs") if not {"obj","bin"}.intersection(q.parts)) if lang=="C#" else SIZE
    n=target-len(t.encode()); assert n>=len(start)+len(end)+1,(p,n)
    # Use short comment lines for ordinary editors and avoid trailing whitespace.
    while n>100:
        line=start+' '+'.'* (80-len(start)-len(end)-2)+end+'\n';t+=line;n-=len(line)
    if n: t+=start+'.'*(n-len(start)-len(end)-1)+end+'\n'
    data=t.encode();assert len(data)==target,(p,len(data));p.write_bytes(data)
