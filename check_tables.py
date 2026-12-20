"""Check MATLAB's table cells against the measurements, including column order."""
from audit import read,Path
def cells(name):
    return [s.removesuffix(r'\\').strip().replace(r'\_','_').split(' & ') for s in (Path('rendered')/(name+'.tex')).read_text().splitlines()]
def src(name):return read(Path('reference')/(name+'.csv'))
def values(a,keys):return [a[k] for k in keys.split()]
w=src('micro')
assert len(cells('micro'))==6
for j,row in enumerate(cells('micro')):
    assert row[2:]==values(w[2*j],'expected sonar')+values(w[2*j+1],'expected sonar')
assert [r[1:] for r in cells('counts')]==[values(src('counts')[i],'labels alerts matched missed extra') for i in [1,2,0]]
assert [r[1:] for r in cells('overlap')]==[values(r,'flagged overlap elsewhere') for r in src('overlap')]
assert len(cells('projects'))==37
for a,b,c in zip(cells('projects'),src('projects'),read(Path('repeat/runs.csv'))):
    assert a[:6]==values(b,'project files visited labels alerts matched')
    assert int(a[6])==int(b['matched'])-int(b['onlyProject'])+int(b['onlySingle'])
    for x,y,e in zip(a[7:],[b['wall'],c['wall'],b['peak']],[.0051,.0051,.0501]):
        assert abs(float(x)-float(y))<e
p=read(Path('data/paper.csv'))[0]
assert cells('original')[0][1:]==values(p,'projects reported accepted falsePositiveRate recall')
a=src('counts')[0]
assert cells('original')[1][1:]==['37',a['matched'],'--','%.2f'%(100*int(a['extra'])/int(a['alerts'])),'%.2f'%(100*int(a['matched'])/int(a['labels']))]
x=read(Path('data/recent.csv'))
ref=[r['published'] for r in x]
for i,a in enumerate(cells('smell')):
    b,c=src('smellSummary')[2*i:2*i+2]
    assert a[1:]==[ref[2+i],'%.1f'%(100*float(ref[5+i])),b['events'],b['affected'],'%.1f'%(100*int(b['affected'])/int(b['files'])),c['affected']]
k=src('clones')
for i,a in enumerate(cells('clone')):
    assert a==values(k[i],'minimum eligible clones')+[k[i+4]['clones'],str(int(k[i]['clones'])-int(k[i+4]['clones']))]
assert [a[1:] for a in cells('checks')]==[values(v,'pairs failed exceptions accepted rejected') for v in src('validation')]
obs=values(k[1],'files repos clones largest')+values(src('corpus')[0],'histories pairs')
assert [a[1:] for a in cells('datasets')]==[[a,b] for a,b in zip(ref[8:14],obs)]
assert list(map(lambda name:len(cells(name)),['smell','clone','checks','datasets']))==[3,4,3,6]
print('All nine MATLAB tables agree with their source columns.')
