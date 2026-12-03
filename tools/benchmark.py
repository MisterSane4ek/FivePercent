"""Repeat identical workloads; report end-to-end wall time, not pure CPU speed."""
import argparse
import csv
from pathlib import Path
import shutil
import statistics
import subprocess
import tempfile
import time
import platform
from verify import MANIFEST, prepare, operands


def checksum(n):
    # Closed-form sum, independently of the timed loop.
    q,r=divmod(n,997)
    return (3*(q*996*997//2+r*(r-1)//2)+7*n)%1000003


def timed(cmd, expected):
    start=time.perf_counter_ns()
    proc=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=180)
    ms=(time.perf_counter_ns()-start)/1e6
    parts=proc.stdout.split()
    if len(parts) not in (1,2) or int(parts[0])!=expected:raise ValueError('checksum/result mismatch')
    loop=int(parts[1])/1e6 if len(parts)==2 else None
    if loop is not None and loop<0:raise ValueError('negative clock interval')
    return ms,loop

def peak_rss(cmd,expected,work):
    if platform.system()!='Linux' or not Path('/usr/bin/time').exists():return None
    path=Path(work)/'rss.txt'
    proc=subprocess.run(['/usr/bin/time','-f','%M','-o',str(path),*cmd],capture_output=True,text=True,check=True,timeout=180)
    if int(proc.stdout.split()[0])!=expected:raise ValueError('memory run checksum mismatch')
    return int(path.read_text().strip())/1024


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--iterations',type=int,default=1000000)
    p.add_argument('--repeat',type=int,default=3)
    p.add_argument('--language',action='append',help='exact manifest language; repeat to select multiple')
    p.add_argument('--csv',type=Path)
    p.add_argument('--memory',action='store_true',help='separate GNU time peak RSS run on Linux')
    args=p.parse_args()
    if not 1<=args.iterations<=100000000 or not 1<=args.repeat<=20:p.error('iterations 1..100000000; repeat 1..20')
    if args.language and not set(args.language)<= {m['language'] for m in MANIFEST}:p.error('unknown language')
    rows=[];failed=False
    print(f'{args.iterations:,} iterations, median of {args.repeat} runs; process startup included; compilation excluded.')
    for m in MANIFEST:
        name=m['language']
        if args.language and name not in args.language:continue
        with tempfile.TemporaryDirectory() as work:
            try:
                cmd=prepare(m,work)
                if not cmd or not m.get('benchmark'):print(f'{name:12} SKIP (manual or missing toolchain)',flush=True);continue
                probe=cmd+operands(m,2,'+',2)
                batch=cmd+['--bench',str(args.iterations)]
                timed(probe,4);timed(cmd+['--bench','1000'],checksum(1000))
                small=statistics.median(timed(probe,4)[0] for _ in range(args.repeat))
                samples=[timed(batch,checksum(args.iterations)) for _ in range(args.repeat)]
                large=statistics.median(v[0] for v in samples)
                loops=[v[1] for v in samples if v[1] is not None]
                inner=statistics.median(loops) if loops else None
                rss=peak_rss(batch,checksum(args.iterations),work) if args.memory else None
                row={'language':name,'iterations':args.iterations,'repeat':args.repeat,'small_call_ms':round(small,3),'batch_ms':round(large,3),'loop_ms':round(inner,3) if inner is not None else None,'peak_rss_mib':round(rss,2) if rss is not None else None,'checksum':checksum(args.iterations)}
                rows.append(row);print(f'{name:12} small call {small:10.3f} ms | batch {large:10.3f} ms | loop {str(row["loop_ms"]):>10} ms | RSS {str(row["peak_rss_mib"]):>8} MiB | checksum OK',flush=True)
            except Exception as e:print(f'{name:12} ERROR {e}',flush=True);failed=True
    if args.csv:
        with args.csv.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=['language','iterations','repeat','small_call_ms','batch_ms','loop_ms','peak_rss_mib','checksum']);w.writeheader();w.writerows(rows)
    if failed:raise SystemExit(1)
if __name__=='__main__':main()
