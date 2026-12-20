"""Pin downloadable artifacts and verify uncompressed data, independent of ZIP prefix."""
from pathlib import Path
import hashlib,zipfile,subprocess
def contents(p):
    h=hashlib.sha256()
    with zipfile.ZipFile(p) as z:
        assert z.comment==b'e42d93f01818835e1e188f8ac2e196428d29118b'
        for name in sorted(z.namelist()):
            if not name.endswith('/'):
                h.update(name.partition('/')[2].encode())
                h.update(hashlib.sha256(z.read(name)).digest())
    return h.hexdigest()

def retrieve(name,url,digest):
    p=Path('.cache')/name
    temp=p.with_suffix('.part')
    if not p.exists():
        subprocess.run(['curl','--retry','4','--retry-all-errors','--connect-timeout','40','-fsSL',url,'-o',temp],check=True)
        p=temp
    if name=='repair.zip':
        actual=contents(p)
    else:
        h=hashlib.sha256()
        with p.open('rb') as f:
            while chunk:=f.read(1048576):h.update(chunk)
        actual=h.hexdigest()
    if actual!=digest:raise ValueError('Bad input: '+name)
    if p==temp:p.replace(Path('.cache')/name)
    print('verified',name,flush=True)

if __name__=='__main__':
    base='https://ndownloader.figshare.com/files/'
    retrieve('sn.zip',base+'55006856','bd890160b9341f903532649575dc5e1cb5445cc67b3c11e0a6d22a594fa2926a')
    retrieve('sn.csv',base+'55010249','7ccc0a1ea33a9c11effffdf0f050d020cfe4d2adb52716e64ba7fd7c33e205e1')
    retrieve('AlWf.db',base+'58767130','5791d157450516eda0d149bda8319f480830a5e3851189bd16ada0f63609ca82')
    retrieve('repair.zip','https://codeload.github.com/sabdo4959/ICSME2026-GHA-Repair/zip/e42d93f01818835e1e188f8ac2e196428d29118b','dbc73a4f16ab8b8b61fd2311728e2cee7d41206f8f14afe3e3c236b20e5311ad')
