"""Recompute whole-workflow clones from the authors' indexed AST leaves.
One tree in memory at a time. Compare sorted child hashes with ordered steps.
"""
from measure import save,Path,sys
from itertools import groupby
from collections import Counter
from hashlib import sha256
import duckdb

SQL=r"""
WITH leaves AS (
 SELECT file_id,path,abstract_path,
 CASE WHEN abstract_path=['#','jobs','*','steps','*','uses']
      THEN regexp_replace(real_value,'([^@]+)(@[^@]+)?','\1')
      WHEN abstract_path IN (['#','jobs','*','steps','*','name'],['#','jobs','*','name'],['#','name'])
      THEN regexp_replace(real_value,'.+','__NAME_TOKEN__')
      ELSE real_value END AS val
 FROM merged)
SELECT file_id,path,sha256(sha256(coalesce(val,'')) || '+' || cast(abstract_path as varchar))
FROM leaves
"""
def fold(t,path=()):
    if isinstance(t,str):
        return t,t
    children=[(key,*fold(v,path+(key,))) for key,v in t.items()]
    left=sorted(a for _,a,_ in children)
    if len(path)==4 and path[1]=='jobs' and path[-1]=='steps' and all(k.isdigit() for k,_,_ in children):
        right=[b for _,_,b in sorted(children,key=lambda x:int(x[0]))]
    else:
        right=sorted(b for _,_,b in children)
    def digest(xs):
        return sha256('+'.join(xs).encode()).hexdigest()
    a=digest(left)
    return a,a if left==right else digest(right)

def stream(c):
    while batch:=c.fetchmany(8192):
        yield from batch

def run(out):
    db=duckdb.connect('.cache/AlWf.db',read_only=True,config={'threads':1,'memory_limit':'256MB'})
    owners=dict(db.sql('select file_id,owner_repository from repositories').fetchall())
    db.execute(SQL)
    seen=set()
    rows=[]
    for file,leaves in groupby(stream(db),lambda z:z[0]):
        assert file not in seen
        seen.add(file)
        tree={}
        for n,(_,path,h) in enumerate(leaves,1):
            t=tree
            for k in path[1:-1]:
                t=t.setdefault(k,{})
            assert path[-1] not in t
            t[path[-1]]=h
        a,b=fold(tree,('#',))
        rows.append((n,a,b))
    repo_count=len({owners[f] for f in seen})
    print('indexed workflows and repos',len(rows),repo_count)
    result=[]
    for i,label in [(1,'sorted'),(2,'ordered')]:
        for minimum in [1,5,10,20]:
            counts=Counter(x[i] for x in rows if x[0]>=minimum)
            dup=[k for k in counts.values() if k>=2]
            result.append(dict(mode=label,minimum=minimum,files=len(rows),repos=repo_count,eligible=sum(counts.values()),
                               clones=sum(dup),classes=len(dup),largest=max(dup)))
            print(result[-1])
    save(out/'clones.csv',result,'mode minimum files repos eligible clones classes largest')
    db.close()
if __name__=='__main__':run(Path(sys.argv[1]))
