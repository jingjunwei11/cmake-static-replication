"""Run Kim & Lee's released structural check on developer pairs, never execute YAML."""
import contextlib,csv,hashlib,io,sys,zipfile,tempfile
from pathlib import Path
from measure import save
from collections import Counter

def histories(z,root,filename):
    return list(csv.DictReader(io.StringIO(z.read(root+'data/'+filename).decode())))

def run(out):
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile('.cache/repair.zip') as z:
        root=z.namelist()[0]
        assert z.comment==b'e42d93f01818835e1e188f8ac2e196428d29118b'
        for name in ['parser','enhanced_key_structure_verifier']:
            code=z.read(root+'src/verification/'+name+'.py')
            assert hashlib.sha256(code).hexdigest()==HASH[name]
            (Path(tmp)/(name+'.py')).write_bytes(code)
        sys.path.insert(0,tmp)
        from enhanced_key_structure_verifier import verify_enhanced_structural_equivalence as verify
        hist=histories(z,root,'evolution_study_metadata.csv')
        pairs=histories(z,root,'GHA-Evo-7K/workflow_pairs_metadata.csv')
        print('Evolution histories, repos, input pairs:',len(hist),len({r['repository'] for r in hist}),len(pairs),flush=True)
        rows=[]
        for i,r in enumerate(pairs):
            paths=[]; different=0
            for k in ('step1','step2'):
                name=r[k+'_file']
                raw=z.read(root+'data/GHA-Evo-7K/'+k+'/'+name)
                different += int(hashlib.sha256(raw).hexdigest()!=name)
                p=Path(tmp)/k
                p.write_bytes(raw)
                paths.append(p)
            state='';keys=steps=values=''
            with contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()):
                try:
                    d=verify(*paths)
                except Exception as e:
                    state=type(e).__name__
                else:
                    state=d.get('reason') or ('pass' if d['safe'] else 'reject')
                    if 'total_issues' in d:
                        keys,steps,values=[len(d[k+'_issues']) for k in ('key_structure','steps','structural_value')]
            rows.append(dict(pair=i+1,changed=different,state=state,keys=keys,steps=steps,values=values,
                          distance=int(r['edit_distance']),improved=r['actionlint_improved']))
            if len(rows)%1000==0: print(len(rows),Counter(x['state'] for x in rows),flush=True)
        print('Structural verifier:',Counter(x['state'] for x in rows))
        save(out/'workflows.csv',rows,'pair changed state keys steps values distance improved')
        save(out/'corpus.csv',[dict(histories=len(hist),repos=len({r['repository'] for r in hist}),pairs=len(pairs))],'histories repos pairs')
HASH = {'parser': '4365c41891ce13c1da1e246fb98d8f8afa00afb30a43fbd3ae450bbd8d2c4e38', 'enhanced_key_structure_verifier': '270577358d10dc0a0c219e5b9c9bc64178ef04662c3b3b6f2ae162f181ec65bc'}
if __name__=='__main__':run(Path(sys.argv[1]))
