"""Single-file, paired revisions and controlled path examples. Never run input scripts."""
from measure import *
from compare import baseline
import tempfile,shutil
def single(root,file):
    r=subprocess.run([sys.executable,str(ENTRY),'-f',str(file)],cwd=root,capture_output=True,
                     env={**os.environ,'PYTHONHASHSEED':'0','PYTHONUTF8':'1'})
    if r.returncode:raise RuntimeError(r.stderr.decode())
    raw=r.stdout.decode()
    assert 'Break for time' not in raw
    return sonar(raw)
def cases():
    for state in ('bare','trail','either'):
        for use in ('set','macro'):
            for sep in (False,True):
                start='set(P "${CMAKE_CURRENT_SOURCE_DIR}/data%s")'
                if state=='either': pre=['if(CHOICE)','  '+start%'/', 'else()', '  '+start%'','endif()']
                else:pre=[start%('/' if state=='trail' else '')]
                src='"${P}'+('/' if sep else '')+'file.txt"'
                stmt='set(OUT '+src+')' if use=='set' else 'add_string_config(G ID '+src+' '+src+')'
                yield state+'-'+use+'-'+str(int(sep)),pre+[stmt],state=='either' or (state=='trail')==sep
def controls(out):
    tests=HERE/'tests'
    tests.mkdir(exist_ok=True)
    rows=[]
    for name,lines,bad in cases():
        f=Path(name+'.cmake')
        src='\n'.join(lines)+'\n'
        if (tests/f).exists():assert (tests/f).read_text()==src
        else:(tests/f).write_text(src)
        alerts=single(tests,f)
        hits={k:int(any(n==len(lines) for n,rule in method(tests/f))) for k,method in baseline.items()}
        rows.append(dict(case=name,expected=int(bad),sonar=int(any(n==len(lines) and k=='Invalid Operation' for _,n,k in alerts)),**hits))
    save(out/'micro.csv',rows,'case expected sonar tree lang style')
def trials(out):
    logs=out/'variations';logs.mkdir()
    projects=Path('cmake_projects')
    for tag,p in [('d3b1a3','CppKAI'),('d3fb97','CppKAI'),('prefix','wxLauncher'),('assign','softwarecontainer')]:
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            work=root/projects/p
            shutil.copytree(ROOT/projects/p,work,ignore=shutil.ignore_patterns('*.ansi'))
            f=work/'CMakeLists.txt'
            if p=='CppKAI':
                for suffix in ('Test','Test/Language'):
                    directory=work/suffix
                    directory.mkdir()
                    shutil.copyfile(HERE/'.cache'/('kai.'+tag+'.'+directory.name),directory/'CMakeLists.txt')
            else:
                lines=f.read_text().splitlines(keepends=True)
                if p=='wxLauncher':
                    head='cmake_projects/GDExtensionTemplate/CMakeLists.txt:102'
                    assert lines[123].startswith(head)
                    lines[123]=lines[123][len(head):]
                else:
                    for n in (169,171,173):
                        a=re.findall(r'"(\$\{SYS_CONFIG_DIR\}/[^"]+)"',lines[n-1])
                        assert len(a)==2 and a[0]==a[1]
                        lines[n-1]=f'set(SAMPLE{n} "{a[0]}")\n'
                f.write_text(''.join(lines))
            d=logs/tag
            (d/'logs').mkdir(parents=True)
            info=run_project(root,p,d)
            print(tag,info,flush=True)
            if tag=='prefix':
                save(d/'others.csv',[dict(tool=k,line=n,rule=c) for k,fn in baseline.items() for n,c in fn(f)],'tool line rule')
def files(out):
    paths=sorted(set(x.rsplit(':',1)[0] for group in json.loads((ROOT/'benchmark.json').read_text()).values() for x in group))
    rows=[]; examined=[]
    for f in paths:
        if not (ROOT/f).exists():continue
        found=single(ROOT,Path(f))
        examined.append(dict(file=f,alerts=len(found)))
        for path,n,k in found:rows.append(dict(file=path,line=n,rule=k))
    assert len(examined)==59
    save(out/'single.csv',rows,'file line rule')
    save(out/'single-files.csv',examined,'file alerts')
if __name__=='__main__':
    dest=Path(sys.argv[1]).resolve()
    controls(dest);trials(dest);files(dest)
