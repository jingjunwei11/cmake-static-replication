"""Shared order controls for whole-workflow comparison and structural validation."""
from workflows import HASH
from measure import save,Path,sys
from clones import fold
import tempfile,zipfile,hashlib
from ruamel.yaml import YAML

def digest(doc):
    # The controls have no names, action versions or lists other than steps.
    # Keep the single job id fixed. Only the step indices need abstraction.
    tree=YAML(typ='safe').load(doc)
    def prep(node,path):
        if isinstance(node,dict):
            return {k:prep(v,path+(k,)) for k,v in node.items()}
        if isinstance(node,list):
            return {str(i):prep(v,path+('*',)) for i,v in enumerate(node)}
        return hashlib.sha256(repr((path,node)).encode()).hexdigest()
    return fold(prep(tree,('#',)),('#',))

def run(out):
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile('.cache/repair.zip') as z:
        for name,h in HASH.items():
            code=z.read(z.namelist()[0]+'src/verification/'+name+'.py')
            assert hashlib.sha256(code).hexdigest()==h
            (Path(tmp)/(name+'.py')).write_bytes(code)
        sys.path.insert(0,tmp)
        from enhanced_key_structure_verifier import verify_enhanced_structural_equivalence as verify
        base=Path('tests/order/original.yml')
        a,b=digest(base.read_text())
        rows=[]
        for file in sorted(base.parent.glob('*.yml')):
            c,d=digest(file.read_text())
            rec=verify(base,file)
            rows.append(dict(case=file.stem,sorted=int(a==c),ordered=int(b==d),accepted=int(rec['safe']),stepIssues=len(rec['steps_issues'])))
        print(rows)
        save(out/'order.csv',rows,'case sorted ordered accepted stepIssues')
if __name__=='__main__':run(Path(sys.argv[1]))
