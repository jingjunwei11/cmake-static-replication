from measure import *
import shutil,tempfile
def run(out):
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        p=Path('cmake_projects/vm_manager')
        shutil.copytree(ROOT/p,root/p,ignore=shutil.ignore_patterns('*.ansi'))
        file=root/p/'src/CMakeLists.txt'
        old=file.read_text()
        assert old.count('/services/protos/gens/)')==1
        file.write_text(old.replace('/services/protos/gens/)','/services/protos/gens)'))
        (out/'logs').mkdir(parents=True)
        print(run_project(root,'vm_manager',out))
if __name__=='__main__':run(Path(sys.argv[1])/'variations/vm')
