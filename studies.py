"""Offline summaries and checks for three companion papers."""
from audit import read,save,Path,sys,Counter
import tempfile

def summarize(d,out):
    order=read(d/'order.csv')
    assert [(a['case'],a['sorted'],a['ordered'],a['accepted']) for a in order]==[('changed','0','0','0'),('original','1','1','1'),('swapped','1','0','0')]
    r=read(d/'workflows.csv')
    corpus=read(d/'corpus.csv')[0]
    assert int(corpus['histories'])==13380 and len(r)==int(corpus['pairs'])==6998
    assert [int(a['pair']) for a in r]==list(range(1,len(r)+1))
    total=[]
    for label,sub in [('small',[x for x in r if int(x['distance'])<=1]),
                      ('large',[x for x in r if int(x['distance'])>1]),('all',r)]:
        c=Counter(x['state'] for x in sub)
        total.append(dict(group=label,pairs=len(sub),failed=c['parsing_failed'],exceptions=len(sub)-c['parsing_failed']-c['pass']-c['reject'],accepted=c['pass'],rejected=c['reject']))
    save(out/'validation.csv',total,'group pairs failed exceptions accepted rejected')
    for x in r:
        if x['state'] in ['pass','reject']:
            assert (sum(int(x[k]) for k in ['keys','steps','values'])==0)==(x['state']=='pass')
    s=read(d/'smells.csv')
    assert len(s)==2428
    labels={x['file'] for x in read(d/'locations.csv') if x['detected']=='1'}
    for x in read(d/'smellSummary.csv'):
        a=[v for v in s if x['scope']=='all' or v['file'].count('/')==2]
        hits={v['file'] for v in a if int(v[x['rule']])}
        assert [len(a),sum(int(v['lines']) for v in a),sum(int(v[x['rule']]) for v in a),len(hits),len(hits&labels)]==[int(x[k]) for k in ('files','lines','events','affected','alsoSonar')]
    assert [int(x['wildcard']) for x in read(d/'probe.csv')]==[3,1,3,2]
    clones=read(d/'clones.csv')
    assert len(clones)==8
    for x in clones:
        assert 2*int(x['classes'])<=int(x['clones'])<=int(x['eligible'])<=int(x['files'])
    print('Workflow validation',total[-1])
    print('Whole workflow clones at 5 leaves',clones[1],clones[5])

if __name__=='__main__':
    ref=Path('reference')
    if len(sys.argv)==1:
        with tempfile.TemporaryDirectory() as tmp:
            summarize(ref,Path(tmp))
            assert read(Path(tmp)/'validation.csv')==read(ref/'validation.csv')
    else:
        d=Path(sys.argv[1])
        summarize(d,d)
        if d!=ref:
            for k in ['smells','smellSummary','probe','clones','corpus','workflows','validation','order']:
                print(k,'same as reference:',read(d/(k+'.csv'))==read(ref/(k+'.csv')))
