"""Run the original CMakeSonar CLI on each project in an isolated process."""
from pathlib import Path
import sys, os, platform, json, hashlib, subprocess, time, resource, re, csv, gzip
HERE=Path(__file__).resolve().parent
ROOT=HERE/'.inputs'
ENTRY=(HERE/'.sonar/cmakesonar.py').resolve()
def save(path,rows,keys):
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,keys.split(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def archive(path,txt):
    path.write_bytes(gzip.compress(txt.encode(),mtime=0))
def clean(raw):
    return re.sub(r'\x1b\[[\d;]*m','',raw)
def sonar(raw):
    s=clean(raw)
    issues=re.findall(r'^Type Error: (.*?)\n\s*→ (.*?):(\d+):(\d+)\s*$',s,re.M)
    if len(issues)!=len(re.findall('^Type Error:',s,re.M)):raise ValueError(s[:200])
    return [(f,int(n),msg.split(':')[-1].strip()) for msg,f,n,col in issues]
def run_project(root,project,out):
    d=Path('cmake_projects')/project
    log=root/d/'output.ansi'
    t=time.perf_counter()
    proc=subprocess.Popen([sys.executable,str(ENTRY),'-d',str(d)],cwd=root,
            env={**os.environ,'PYTHONHASHSEED':'0','PYTHONUTF8':'1'},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    _,status,usage=os.wait4(proc.pid,0)
    proc.returncode=os.waitstatus_to_exitcode(status)
    elapsed=time.perf_counter()-t
    err=proc.stderr.read().decode();proc.stderr.close()
    if proc.returncode:raise RuntimeError(err)
    raw=log.read_text(encoding='utf8')
    if 'Break for time' in raw:raise RuntimeError('Analyzer internal cutoff: '+project)
    findings=sonar(raw)
    # Keep messages, locations and timing. Snippet lines belong to upstream projects.
    brief='\n'.join(x for x in clean(raw).splitlines() if x.startswith(('Total runtime','Type Error:')) or x.lstrip().startswith('→'))+'\n'
    assert sonar(brief)==findings
    (out/'logs'/(project+'.txt')).write_text(brief,encoding='utf8')
    it,secs=re.search(r'Total runtime (\d+) and time ([\d.e-]+)',raw).groups()
    return dict(project=project,files=len(list((root/d).rglob('CMakeLists.txt'))),wall=round(elapsed,4),
                peak_MiB=round(usage.ru_maxrss/(1048576 if sys.platform=='darwin' else 1024),2),
                passes=it,inference=round(float(secs),5),alerts=len(findings),exit=proc.returncode)
def main(out):
    (out/'logs').mkdir(parents=True)
    (out/'system.txt').write_text(f'{platform.system()} {platform.release()} {platform.machine()}\nPython {platform.python_version()}\nUTC {time.strftime("%Y-%m-%d %H:%M:%S",time.gmtime())}\n')
    projects=sorted(p.name for p in (ROOT/'cmake_projects').iterdir() if p.is_dir())
    assert len(projects)==37
    rows=[]
    for name in sorted(projects,key=lambda x:(x!='root',x)):
        result=run_project(ROOT,name,out)
        rows.append(result); print(*result.values(),flush=True)
        save(out/'runs.csv',sorted(rows,key=lambda r:r['project']),'project files wall peak_MiB passes inference alerts exit')
if __name__=='__main__':main(Path(sys.argv[1]))
