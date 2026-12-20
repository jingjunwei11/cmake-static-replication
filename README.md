# 构建脚本与持续集成工作流的静态程序分析

四篇 2025 至 2026 年论文的实验代码和复查材料。运行时只对公开脚本、语法树索引及工作流进行静态分析，不运行构建命令和工作流，无需 GPU、模型或 API 密钥。

| 研究 | 实际运行范围 | 主要结果 |
|---|---|---|
| [OOPSLA 2026 · CMakeSonar](https://doi.org/10.1145/3798218) | 37 个目录入口，159 条标注 | 匹配 154 条，摘要报告 155 |
| [ASE 2025 · Sniffer](https://doi.org/10.1109/ASE63991.2025.00246) | 作者的三项规则迁移到全部 2428 份 CMake 文件 | 通配符 972 条记录，涉及 145 份文件 |
| [SANER 2026 · Cardoen 等](https://doi.org/10.1109/SANER67736.2026.00028) | 从公开索引重建 118363 棵工作流树，统计整份克隆 | 15687 份与论文相同，保留步骤顺序后 15679 份 |
| [ICSME 2026 · GHA-Repair](https://github.com/sabdo4959/ICSME2026-GHA-Repair) | 用作者结构验证模块检查全部 6998 对开发者修改 | 250 对通过，2980 对拒绝，3727 对未解析，41 对异常 |

以上只复现指定范围。Sniffer 没有重建历史上的 443 份脚本。工作流实验不计算局部克隆，不生成补丁，也不复现模型修复指标。

## 运行

使用 macOS 或 Linux，在 Python 3.12 及以上环境中运行。测试版本为 CPython 3.14.10。

~~~sh
git clone --branch v2.0 https://github.com/jingjunwei11/cmake-static-replication.git
cd cmake-static-replication
./run.sh
~~~

- [操作手册](MANUAL.md)包括系统要求、输入校验、快速演示、参数和结果解读。
- 只核对已有日志可执行 ./run.sh audit。只运行 12 个微基准可执行 ./run.sh micro。
- [作者源码清单](data/code.json)、[测试集清单](data/inputs.json)和[作者逐项标注](data/benchmark.json)对应固定提交。首次运行自动获取原始材料。读取脚本时不执行其中的 CMake 命令。
- [微基准](tests)、[分析程序](measure.py)、[扩展实验](extensions.py)、[MATLAB 制图](matlab/draw.m)、[图表](rendered)和两轮日志直接存放于仓库。
- [文献和软件来源](SOURCES.md)列出原论文、公开实现、测试集和外部依赖。

## 复查结果

CMakeSonar 作者报告检出 155 项，召回率为 97.48%。公开版本含 37 个目录入口和 159 个文件、行号、类别三元组。两轮项目分析均发出 161 条告警，匹配 154 条标注（96.86%）。5 条标注未匹配，另有 7 条告警不在标注中。多出告警不等同于确认为误报。

| 内容 | 可复查材料 |
|---|---|
| 原论文实验 | [会议摘要](https://2026.splashcon.org/details/oopsla-2026/19/CMakeSonar-A-Static-Approach-to-Detecting-CMake-Bugs-with-a-Fine-Grained-Type-System)和[报告数值](data/paper.csv) |
| 项目复现 | [第一轮](reference/runs.csv)、[第二轮](repeat/runs.csv)、[各入口汇总](reference/projects.csv) |
| 文件读取与命中 | [前端读取记录](reference/visited.csv)、[逐项比对](reference/locations.csv)、[类别汇总](reference/counts.csv) |
| 检查器对照 | [行级结果](reference/overlap.csv)、[规则记录](reference/other.csv)、[异常文件](reference/errors.csv) |
| 局部对照 | [独立脚本](reference/single-files.csv)、[微基准](reference/micro.csv)、[改变输入后的日志](reference/variations) |
| 资源开销 | [新目录完整运行记录](reference/end-to-end.log)及[运行环境](reference/system.txt) |
| 图表重建 | [MATLAB R2025b 工作流](https://github.com/jingjunwei11/cmake-static-replication/actions/runs/50638618597)和[表格核对程序](check_tables.py) |
| 构建规则 | [全部文件](reference/smells.csv)、[统计](reference/smellSummary.csv)、[最小输入](tests/sniffer) |
| 工作流克隆 | [长度阈值和两种顺序](reference/clones.csv)、[算法](clones.py) |
| 结构验证 | [逐对判定](reference/workflows.csv)、[分组统计](reference/validation.csv)、[换序对照](reference/order.csv) |

16 GiB 内存的 ARM64 Mac 上，CMakeSonar 两轮项目分析分别用时 107.79、99.32 秒。新目录的一键试验复用下载好的输入，包含环境创建，全程 186.69 秒，峰值常驻内存约 394 MiB。首次下载约 1.12 GiB，计算与下载耗时随机器和网络变化。
