"""Obtain pinned distributions. Write only files matching the local SHA-256 lists."""
import hashlib,json,subprocess,sys,tarfile
from pathlib import Path
cache=Path('.cache')
cache.mkdir(exist_ok=True)
def valid(p,h):return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h
def download(url,p):
    if not p.exists():
        tmp=p.with_suffix('.part')
        subprocess.run(['curl','--retry','4','--connect-timeout','40','-fLSs',url,'-o',tmp],check=True)
        tmp.replace(p)
def fetch(repo,sha,target,entries):
    if not all(valid(target/k,h) for k,h in entries.items()):
        fn=cache/(repo+'.tar.gz')
        download('https://codeload.github.com/CMakeSonar/'+repo+'/tar.gz/'+sha,fn)
        with tarfile.open(fn,'r|gz') as tf:
            for item in tf:
                k=item.name.partition('/')[2]
                if k not in entries or not item.isfile():continue
                b=tf.extractfile(item).read()
                if hashlib.sha256(b).hexdigest()!=entries[k]:raise ValueError(k)
                dest=target/k
                dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    for k,h in entries.items():
        if not valid(target/k,h):raise RuntimeError('Checksum failed: '+k)
    print(repo,len(entries),'verified',flush=True)
fetch('CMakeSonar-code','9cfa9385e87e327d39b3d2dd0c4455cf91a17555',Path('.sonar'),json.loads(Path('data/code.json').read_text()))
if '--micro' in sys.argv:sys.exit()
manifest=json.loads(Path('data/inputs.json').read_text())
manifest['benchmark.json']='5f3e2aaabb80b86b6d4dc25f8ee7aae9aaa69fc3c11a892484e9e4d32ede4389'
target=Path('.inputs')
fetch('CMakeSonar-Benchmark','1a75e9ee9c1c6f46f206fc5d8f0043e44bc6ef35',target,manifest)
if not valid(Path('data/benchmark.json'),manifest['benchmark.json']):raise ValueError('labels')
for sha,root,test,lang in [
('d3b1a3b2a0ad99a6810314b3e93ef33929c60a9b','07a4116b33436987fae0779a126237bf8da682aad677e528234fc97c145b88f2','e3ac8a28c28c56b589a208710999ba49e2a2785f1436e706615b16ce05e2168b','275631a57de8784bed536a5172b271eafe24a8af0eaa06d65efa2485f5c27fdb'),
('d3fb97da74fd01e510894f6da88def8a54227dd9','07a4116b33436987fae0779a126237bf8da682aad677e528234fc97c145b88f2','fefc6c6611ec94e78408275d1703e1bcac7365fdbb73b63256b2fb2a41736da8','14d7f18bc8bc93bf9ed1549c6990265de05634ea9ee9310e5b7dd517c3aaa484')]:
    for sub,suffix,h in [('', '',root),('Test/','.Test',test),('Test/Language/','.Language',lang)]:
        p=cache/('kai.'+sha[:6]+suffix)
        download('https://raw.githubusercontent.com/cschladetsch/CppKAI/'+sha+'/'+sub+'CMakeLists.txt',p)
        if not valid(p,h):raise ValueError(p)
    if not valid(target/'cmake_projects/CppKAI/CMakeLists.txt',root):raise ValueError('root')
    print(sha,'verified')
