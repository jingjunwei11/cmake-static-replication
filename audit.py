"""Rebuild all summary counts from diagnostics, never from the publication."""
from measure import *
from collections import Counter
def read(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def keys(d):
    reports=set()
    rows=read(d/'runs.csv')
    assert len(rows)==37 and sum(int(r['files'])for r in rows)==2428
    for row in rows:
        assert row['exit']=='0'
        log=(d/'logs'/(row['project']+'.txt')).read_text(encoding='utf8')
        y=sonar(log)
        assert len(y)==int(row['alerts']) and 'Break for time' not in log
        reports.update(y)
    assert len(reports)==sum(int(r['alerts']) for r in rows)
    total=sum(float(r['wall']) for r in rows)
    print(d,'seconds',round(total,3),'peak MiB',max(float(r['peak_MiB'])for r in rows),
          'ROOT share',round(100*sum(float(r['wall'])for r in rows if r['project']=='root')/total,2))
    return reports
def lines(r):return {(f,n) for f,n,*_ in r}
def analyze(d,out):
    out.mkdir(exist_ok=True,parents=True)
    src=json.loads((HERE/'data/benchmark.json').read_text())
    gold={(item.split(':')[0],int(item.split(':')[1]),k) for k,v in src.items() for item in v}
    public=set(json.loads((HERE/'data/inputs.json').read_text()))
    assert len(gold)==159 and len(public)==2428
    pred=keys(d)
    if (d.parent/'repeat/runs.csv').exists():assert pred==keys(d.parent/'repeat')
    seen={r['file'] for r in read(d/'visited.csv')}
    canon={f.casefold():f for f in public}
    assert len(canon)==len(public)
    print('case variants',len(seen-public))
    seen={canon[f.casefold()] for f in seen}
    assert seen<=public
    sample={r['file'] for r in read(d/'single-files.csv')}
    assert sample=={f for f,n,k in gold if f in public}
    alone={(r['file'],int(r['line']),r['rule'])for r in read(d/'single.csv')}
    cols='file line rule labeled detected single available visited'
    details=[dict(zip(cols.split(),[*item,int(item in gold),int(item in pred),int(item in alone),int(item[0] in public),int(item[0] in seen)])) for item in sorted(gold|pred|alone)]
    save(out/'locations.csv',details,cols)
    print('files read',len(seen),'unique lines',len(lines(gold)),len(lines(pred)),len(lines(gold)&lines(pred)))
    print('missing',[(f,n,f in seen)for f,n,k in sorted(gold-pred)])
    totals=[]
    for group in ['All']+list(src):
        a={t for t in gold if group in ('All',t[2])}
        b={t for t in pred if group in ('All',t[2])}
        entry=dict(group=group,labels=len(a),alerts=len(b),matched=len(a&b),missed=len(a-b),extra=len(b-a),single=len(a&alone),both=len(a&alone&b))
        print(entry);totals.append(entry)
    save(out/'counts.csv',totals,'group labels alerts matched missed extra single both')
    by=[]
    for r in read(d/'runs.csv'):
        name=r['project']
        def sub(x):return {t for t in x if t[0].split('/')[1]==name}
        a,b=sub(gold),sub(pred)
        by.append(dict(project=name,files=r['files'],visited=len(sub((f,) for f in seen)),labels=len(a),alerts=len(b),matched=len(a&b),onlyProject=len((a&b)-alone),onlySingle=len((a&alone)-b),wall=r['wall'],peak=r['peak_MiB']))
    save(out/'projects.csv',by,'project files visited labels alerts matched onlyProject onlySingle wall peak')
    errs=read(d/'errors.csv');other=read(d/'other.csv')
    common=sample-{r['file']for r in errs}
    summaries=[]
    for k in ['sonar','single','tree','lang','style']:
        values=[(r['file'],int(r['line']),r['rule']) for r in other if r['tool']==k]
        values={'sonar':pred,'single':alone}.get(k,values)
        flagged={(f,n)for f,n,c in values if n>0 and f in common}
        targets={(f,n)for f,n,c in gold if f in common}
        row=dict(tool=k,files=len(common),marked=len(targets),flagged=len(flagged),overlap=len(flagged&targets),elsewhere=len(flagged-targets))
        summaries.append(row);print(row)
    save(out/'overlap.csv',summaries,'tool files marked flagged overlap elsewhere')
    for k in ('d3b1a3','d3fb97','assign','prefix','vm'):
        log,=(d/'variations'/k/'logs').glob('*.txt')
        v=set(sonar(log.read_text()))
        b={t for t in pred if t[0].split('/')[1]!=log.stem}|v
        print(k,len(b),len(b&gold),len(b-gold))
    assert len(read(d/'micro.csv'))==12
    if d.resolve()==(HERE/'reference').resolve():
        assert len(read(d/'errors.csv'))==9
        assert sum(r['expected']=='1' for r in read(d/'micro.csv'))==8
        assert sum(r['sonar']=='1' for r in read(d/'micro.csv'))==4
        assert not sonar((d/'variations/vm/logs/vm_manager.txt').read_text())
        assert all(r['tool']!='tree' for r in read(d/'variations/prefix/others.csv'))
        assert len(pred)==161 and len(pred&gold)==154
    return pred
if __name__=='__main__':
    if len(sys.argv)==1:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            analyze(Path('reference'),Path(td))
            for p in Path(td).glob('*.csv'):assert read(p)==read(Path('reference')/p.name),p.name
        print('Archived counts verified')
    else:
        d=Path(sys.argv[1]);pred=analyze(d,d)
        if d.resolve()!=(HERE/'reference').resolve():
            diff=pred^keys(HERE/'reference')
            print('Changed triples:',len(diff))
            if diff:print(sorted(diff)[:10])
