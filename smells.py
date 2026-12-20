"""Use only three maintainability checks from the pinned Sniffer archive."""
import ast,contextlib,io,re,zipfile
from audit import read
from measure import ROOT,save,Path,sys,hashlib

def rules():
    with zipfile.ZipFile('.cache/sn.zip') as z:
        ns={'re':re}
        names=['parse_cmake','check_cmake_complexity','check_duplicate_find_package','check_wildcard_usage']
        for name in ['cmake_parser','cmake_security_checks']:
            source=z.read('secure-linter/secure_linter/'+name+'.py')
            module=ast.parse(source)
            module.body=[node for node in module.body if isinstance(node,ast.FunctionDef) and node.name in names]
            import __future__
            exec(compile(module,name,'exec',flags=__future__.annotations.compiler_flag),ns)
        return [ns[k] for k in names]

def run(out):
    assert hashlib.sha256(Path('.cache/sn.zip').read_bytes()).hexdigest()=='bd890160b9341f903532649575dc5e1cb5445cc67b3c11e0a6d22a594fa2926a'
    listing=read(Path('.cache/sn.csv'))
    print('Sniffer manifest:',len(listing),len({x['Repository'] for x in listing}),sum(x['Build Script Link'].endswith('/CMakeLists.txt') for x in listing))
    parse,*checks=rules()
    def scan(file):
        with contextlib.redirect_stdout(io.StringIO()):
            data=parse(file)
        return [len(data['raw_content'].splitlines())]+[len(fn(data)) for fn in checks]
    rows=[]
    for p in sorted((ROOT/'cmake_projects').rglob('CMakeLists.txt')):
        loc,complexity,duplicate,wildcard=scan(p)
        rows.append(dict(file=p.relative_to(ROOT).as_posix(),lines=loc,complexity=complexity,duplicate=duplicate,wildcard=wildcard))
    save(out/'smells.csv',rows,'file lines complexity duplicate wildcard')
    controls=[]
    for p in sorted(Path('tests/sniffer').glob('*.txt')):
        loc,c,d,w=scan(p)
        controls.append(dict(case=p.stem,complexity=c,duplicate=d,wildcard=w))
    save(out/'probe.csv',controls,'case complexity duplicate wildcard')
    labels={r['file'] for r in read(out/'locations.csv') if r['detected']=='1'}
    summary=[]
    for name in ('complexity','duplicate','wildcard'):
        for scope,sub in [('all',rows),('roots',[r for r in rows if r['file'].count('/')==2])]:
            flagged={r['file'] for r in sub if r[name]}
            summary.append(dict(rule=name,scope=scope,files=len(sub),lines=sum(r['lines'] for r in sub),events=sum(r[name] for r in sub),affected=len(flagged),alsoSonar=len(labels&flagged)))
    save(out/'smellSummary.csv',summary,'rule scope files lines events affected alsoSonar')
if __name__=='__main__':run(Path(sys.argv[1]))
