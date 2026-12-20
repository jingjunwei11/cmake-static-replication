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
print('All five MATLAB tables agree with their source columns.')
