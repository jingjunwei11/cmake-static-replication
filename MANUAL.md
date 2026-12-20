# 复现实验操作手册

## 1. 环境与输入

在 macOS、Linux 或 Windows 的 WSL 2 中运行。准备 Python 3.12 或更新版本（含 pip、venv）、curl 和 C 编译器。若系统没有 tree-sitter-cmake 的预编译包，pip 将编译语法模块。首次运行需连接 GitHub、Figshare 和 PyPI，建议预留 4 GiB 磁盘空间。无需 GPU、Docker、JDK、MATLAB 或被分析项目的构建依赖。脚本使用 POSIX 的 wait4 读取进程峰值常驻内存。

源码入口为作者公开的 cmakesonar.py。完整基准归档约 470 MiB，程序从这个压缩包只取全部 2428 个 CMakeLists.txt 与 benchmark.json。源码和项目文件的固定版本、原始链接见 [SOURCES.md](SOURCES.md)。输入文件逐个进行 SHA-256 校验。原始基准不补写任何标注目标。

## 2. 一键运行

~~~sh
git clone --branch v2.0 https://github.com/jingjunwei11/cmake-static-replication.git
cd cmake-static-replication
./run.sh
~~~

也可以下载本仓库 ZIP，解压后进入含 run.sh 的目录，执行 sh run.sh。脚本在 .venv 建立独立环境，按 requirements.txt 安装依赖。已有多个 Python 时可以在首次运行前设置 PYTHON 为解释器路径。结果存入 results 下的 UTC 时间目录，连续两轮可重复运行同一命令。单次调用运行一次全部配置，仓库保留两次独立的项目测量与一次全流程核验。

| 命令 | 用途 |
|---|---|
| ./run.sh audit | 离线读取两轮已归档的诊断及各项对照，不重新下载输入。Python 3.9 及以上可用。 |
| ./run.sh micro | 首次下载分析器与安装依赖，运行 12 个自建路径测试，不下载完整项目包。 |
| ./run.sh | 全部真实项目、前端访问记录、三项检查器对照、12 个微基准、局部干预、单文件对照、三条 Sniffer 规则、工作流克隆与结构验证、换序对照和结果核验。 |
| python3 check_tables.py | 从 CSV 逐行核实 9 份 MATLAB 导出的 LaTeX 表格。 |

若网络中断，使用同一命令重试。压缩包存于 .cache，可从 SOURCES.md 指定的链接手工下载到 .cache/CMakeSonar-Benchmark.tar.gz。结果中的 system.txt 给出实际启动环境。已归档的 end-to-end.log 仅将本机工作目录改写为相对路径。

## 3. 实验顺序与统计

1. measure.py 从每个根目录调用官方 -d 接口。各目录使用新的 Python 进程，串行运行。只保留诊断消息、原始位置、推断时间及轮数，不转发第三方项目的源码片段。若作者程序输出内部超时提示或异常退出，驱动立即报错，避免将部分结果当作成功。作者实现默认迭代时限为 150 秒，较慢设备可能触发该时限。
2. reach.py 通过 Python 文件打开事件记录原始前端读取的文件。大小写不同的路径仅在文件访问计数中归一化。对大小写敏感的系统，所读文件集合可能不同。
3. compare.py 使用 Tree-sitter 的错误节点及缺失节点、cmakelang 默认规则和 cmakelint 默认规则。分别遍历全部文件。errors.csv 单列无正常输出的输入。原始 9 项来自 CMake-Lint，其中 7 份为空文件，2 份为非空脚本。其他检查器不据此退回或改写输入。共同样本只取所有检查器均可比较的标注文件。
4. extensions.py 在临时副本中运行四组对照。d3b1a3 和 d3fb97 分别补入 CppKAI 上游的两份 Test 脚本，prefix 删除 wxLauncher 的一处外来路径文本，assign 将 softwarecontainer 的三处调用各替换成对新变量的赋值。vm.py 只改 vm_manager 父目录脚本的一个斜杠。各组互不累积。另以原始 -f 接口遍历存在的 59 份标注文件。
5. tests 中每个脚本只改变前缀状态、连接处的分隔符和消费路径的命令。两种分支任一违反接缝处恰好一个斜杠的条件即为阳性。该标签描述路径字符串性质，不能解释为实际构建一定失败。
6. audit.py 对比告警三元组。运行后输出 Changed triples，表示当前结果与第一轮归档的对称差元素数，零表示一致。手工复查可直接使用 python3 audit.py results/时间目录，脚本只重建指定目录下的汇总。独立实验不覆盖 reference 或 repeat。

## 4. 三项近期研究的运行方式

完整命令已包含以下步骤。单独复查时可用 .venv/bin/python 执行相应脚本，传入已有的 results/时间目录。所有输入文件均为静态数据。不要在 GitHub 上启用数据集中其他项目的工作流。

- extra_inputs.py 下载 Sniffer 源码和 CSV 清单、约 660 MiB 的 AlWf.db、约 22 MiB 的 GHA-Repair 代码和配对数据。文件名分别为 .cache/sn.zip、.cache/sn.csv、.cache/AlWf.db、.cache/repair.zip。下载链接及内容校验值在脚本末尾。网络中断可重新执行。若手动下载，仍须运行校验。
- smells.py 需要该结果目录的 locations.csv。提取 Sniffer 的原始解析函数和三个独立规则函数，不修改匹配条件，不加载其他检测模块。smells.csv 逐文件记录三类返回条数，smellSummary.csv 按文件去重，alsoSonar 是与项目模式告警文件的交集大小。probe.csv 来自 tests/sniffer 四个示例。清单没有提供逐文件固定版本，原论文数据只供跨语料对照。
- clones.py 以 DuckDB 只读模式、单线程、256 MB 数据库缓冲内存设置扫描作者索引。进程还需 Python 等内存。按文件重建语法树。sorted 按子摘要排序，ordered 保留 steps 的数字下标次序。minimum 表示最少叶数，eligible 是达到阈值的文件数。整份克隆类至少有两份文件。只复现论文第五节的整份文件统计。
- workflows.py 从固定版本归档读取原始验证代码和作者配对表。workflows.csv 的 pair 从 1 开始，按 workflow_pairs_metadata.csv 数据行顺序对应。changed 统计该对中名称和内容摘要不相符的文件数。keys、steps、values 为三类结构问题的条数，空白表示没有结构判定。state 保留原始解析失败状态及异常类型。结构验证直接比较开发者修改对，和模型生成补丁的整套范围验证有不同的输入与判定条件。
- bridge.py 对 tests/order 中的三份合成输入比较整树摘要和步骤判定。studies.py 根据各项输出重算验证分组，核对同一程序的参考记录。出现 same as reference: False 表示当前文件与实测归档不同，应据 CSV 排查。文件系统是否区分大小写会影响部分 CMake 结果。
- ./run.sh audit 离线复核归档中的统计与内部一致性，算法重跑用 ./run.sh。全流程一次运行的计时见 reference/end-to-end.log，原始绝对路径已改为相对路径。图表使用仓库归档数值。

## 5. 结果解释

locations.csv 的 labeled、detected、single、available、visited 分别表示公开标注、项目模式告警、单文件告警、文件存在和项目入口读入文件。single 仅针对有标注且存在的脚本。对比时使用文件相对路径、行号、类别，不要求列号相同。项目级目录在 projects.csv 中按发布快照保留。各级指标的分母如下。

- 159 条标注用于主结果。尽管 CppKAI 的一份脚本缺失，该条记录仍保留。
- 158 条有对应文件的标注用于 59 个文件的配对比较。
- 58 份共同文件有 155 个不同标注行，overlap.csv 仅统计位置重合。这里的 155 和论文摘要列出的 155 个检出含义不同。
- 原论文的误报率为作者报告值。本次的未匹配比例为 7/161，不将无标注位置自动裁定为误报。

## 6. 重画图表

在仓库根目录打开 MATLAB R2025b，执行下列命令。MATLAB 仅负责根据归档 CSV 生成图表，分析器不依赖 MATLAB。

~~~matlab
addpath('matlab')
draw
~~~

输出位于 rendered，包含两幅矢量 PDF 和九个 LaTeX 表格数据文件。随后可运行 python3 check_tables.py 验证数据对应关系。无需安装 MATLAB 即可使用现成图表。
