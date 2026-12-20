"""Record all files read by the original front end. No modification to its parser."""
from measure import *
def collect(out):
    os.chdir(ROOT)
    sys.path.insert(0,str(ENTRY.parent))
    from cmakesonar import utils,cmake_parser
    seen=set()
    def audit(event,args):
        if event=='open' and isinstance(args[0],str) and args[0].endswith('CMakeLists.txt'):
            seen.add(os.path.normpath(args[0]))
    sys.addaudithook(audit)
    rows=[]
    for d in sorted(Path('cmake_projects').iterdir()):
        if not d.is_dir():continue
        seen.clear()
        src=utils.normalize_cmake_code((d/'CMakeLists.txt').read_text(encoding='utf8'))
        cmake_parser.parse_cmake(src,issues={},path=str(d))
        rows.extend(dict(project=d.name,file=f) for f in sorted(seen))
    save(out/'visited.csv',rows,'project file')
if __name__=='__main__':collect(Path(sys.argv[1]).resolve())
