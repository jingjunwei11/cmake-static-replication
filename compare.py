"""Three file-level checkers, same source snapshots; do not run CMake."""
from measure import *
from io import StringIO
from contextlib import redirect_stdout
from tree_sitter import Language, Parser
import tree_sitter_cmake
from cmakelang.lint import lint_util
from cmakelang.lint.__main__ import process_file
from cmakelang import configuration
import cmakelint.main as lint
parser=Parser(Language(tree_sitter_cmake.language()))
def syntax(file):
    tree=parser.parse(file.read_bytes())
    todo=[tree.root_node]
    while todo:
        node=todo.pop()
        if node.is_error or node.is_missing:
            yield node.start_point.row+1,('ERROR' if node.is_error else 'MISSING')
        if node.has_error:todo.extend(reversed(node.children))
def lang(file):
    conf=configuration.Configuration()
    ctx=lint_util.GlobalContext(StringIO()).get_file_ctx(str(file),conf)
    process_file(conf,ctx,file.read_text(encoding='utf-8-sig'))
    for item in ctx.get_lint():
        yield (item.location[0] if item.location else 0),item.spec.idstr
def style(file):
    stream=StringIO()
    with redirect_stdout(stream):lint.ProcessFile(str(file))
    for line in stream.getvalue().splitlines():
        m=re.fullmatch(re.escape(str(file))+r':(\d+): .* \[(.+)\]',line)
        if not m:raise ValueError(line)
        yield int(m[1]),m[2]
baseline={'tree':syntax,'lang':lang,'style':style}
def check(files,out):
    rows=[]; errors=[]
    for name,method in baseline.items():
        t=time.perf_counter()
        for f in files:
            try:hits=list(method(f))
            except Exception as ex:
                errors.append(dict(tool=name,file=f.as_posix(),error=type(ex).__name__,info=str(ex)[:150]));continue
            for n,rule in hits:rows.append(dict(tool=name,file=f.as_posix(),line=n,rule=rule))
        print(name,len(files),len([r for r in rows if r['tool']==name]),time.perf_counter()-t,flush=True)
    save(out/'other.csv',rows,'tool file line rule')
    save(out/'errors.csv',errors,'tool file error info')
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    os.chdir(ROOT)
    files=sorted(Path('cmake_projects').rglob('CMakeLists.txt'))
    assert len(files)==2428
    check(files,out)
