"""Check exact byte balance and actual engine output; missing toolchains are explicit."""
import argparse
import json
import math
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads((ROOT/'tools/manifest.json').read_text())
SIZE=16384

def expand(seq, work):
    return [((v+'.exe') if platform.system()=='Windows' and v=='{tmp}/calc' else v).replace('{src}',str(ROOT/'src')).replace('{tmp}',str(work)) for v in seq]

def prepare(m,work):
    if m['language']=='Assembly' and (platform.system()!='Linux' or platform.machine().lower() not in ('x86_64','amd64')):return None
    command=m['command']
    if not command: return None
    if m['language']=='Python': command=[sys.executable,'{src}/engine.py']
    build=m['build']
    if (build and not shutil.which(build[0])) or (not command[0].startswith('{tmp}') and not shutil.which(command[0])): return None
    if build: subprocess.run(expand(build,work),check=True,capture_output=True,text=True,timeout=120)
    return expand(command,work)

def operands(m,a,op,b):
    if op=='/' and m['language'] in ('Python','JavaScript'):op='idiv'
    return [str(a),op,str(b)]

def expected(a,op,b):
    if op=='+':return a+b
    if op=='-':return a-b
    if op=='*':return a*b
    if op=='/':return (abs(a)//abs(b))*(-1 if (a<0)!=(b<0) else 1)
    raise ValueError('unsupported audit operation')

def balance():
    assert len(MANIFEST)==20 and len({m['language'] for m in MANIFEST})==20
    assert {p.name for p in (ROOT/'src').iterdir() if p.is_file()}=={m['file'] for m in MANIFEST}
    for m in MANIFEST:
        data=(ROOT/'src'/m['file']).read_bytes()
        extra=[q.read_bytes() for q in (ROOT/"native").rglob("*.cs") if not {"obj","bin"}.intersection(q.parts)] if m["language"]=="C#" else []
        total=len(data)+sum(map(len,extra))
        assert total==SIZE and all(b'\r' not in v for v in [data,*extra]),m
        print(f"{m['language']:12} {total:6} bytes  5.0%",flush=True)
    print(f'TOTAL: {SIZE*20} bytes; exact local balance',flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',action='store_true');parser.add_argument('--science',action='store_true');parser.add_argument('--case',nargs=3);args=parser.parse_args()
    balance()
    if not (args.run or args.case or args.science):return
    vectors=[(2,'+',2),(-7,'/',3),(7,'/',-3),(0,'*',999),(10000,'*',-10000),(-5,'-',-9)]
    if args.case:
        a,op,b=args.case;vectors=[(int(a),op,int(b))]
        if max(abs(int(a)),abs(int(b)))>10000:parser.error('audit inputs outside -10000..10000')
    fail=passed=skipped=science_passed=0
    science_vectors=[(2.5,'+',0.25,2.75),(7,'/',2,3.5),(2,'pow',-3,0.125),(144,'sqrt',0,12),(-27,'cbrt',0,-3),(-32,'root',5,-2),(0,'sin',0,0),(0,'cos',0,1),(0,'tan',0,0),(1,'ln',0,0),(8,'log2',0,3),(1000,'log10',0,3),(81,'log',3,4),(7,'percent',200,14),(-5,'abs',0,5),(0,'exp',0,1),(2.9,'floor',0,2),(-2.9,'ceil',0,-2)]
    for m in MANIFEST:
        with tempfile.TemporaryDirectory() as work:
            try:
                cmd=prepare(m,work)
                if not cmd:print(m['language']+': SKIP manual or unavailable toolchain',flush=True);skipped+=1;continue
                for a,op,b in vectors:
                    p=subprocess.run(cmd+operands(m,a,op,b),capture_output=True,text=True,check=True,timeout=20)
                    assert int(p.stdout.strip())==expected(a,op,b),(p.stdout,expected(a,op,b))
                    passed+=1
                print(m['language']+f': PASS {len(vectors)} vectors',flush=True)
                if args.science and m.get('science'):
                    for a,op,b,value in science_vectors:
                        p=subprocess.run(cmd+['--science',str(a),op,str(b)],capture_output=True,text=True,check=True,timeout=20)
                        assert math.isclose(float(p.stdout.strip()),value,rel_tol=1e-12,abs_tol=1e-12),(op,p.stdout,value)
                        science_passed+=1
                    for a,op,b in [(1,'/',0),(-1,'sqrt',0),(-4,'root',0.5),(2,'log',0),(2,'log',1)]:
                        p=subprocess.run(cmd+['--science',str(a),op,str(b)],capture_output=True,text=True,timeout=20)
                        assert p.returncode!=0,(op,a,b,p.stdout)
                        science_passed+=1
                    print(m['language']+': PASS 23 scientific/domain vectors',flush=True)
            except Exception as e: print(m['language']+': FAIL '+str(e),flush=True);fail+=1
    print(f'Passed integer vectors: {passed}; scientific vectors: {science_passed}; failed engines: {fail}; skipped engines: {skipped}')
    if fail:sys.exit(1)
if __name__=='__main__':main()
