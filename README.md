# CMake 构建脚本的静态程序分析

复现 [Han 等的 OOPSLA 2026 论文](https://doi.org/10.1145/3798218)中公开标注集上的 CMakeSonar 检出结果。另以 Tree-sitter、CMake-Lint 和 cmakelint 做行级对照。四种检查方法的目标不同，后三种没有复用 CMakeSonar 的错误定义。

## 运行

使用 macOS 或 Linux，在 Python 3.12 及以上环境中运行。测试版本为 CPython 3.14.10。

~~~sh
git clone --branch v1.0 https://github.com/jingjunwei11/cmake-static-replication.git
cd cmake-static-replication
./run.sh
~~~

- [操作手册](MANUAL.md)包括系统要求、输入校验、快速演示、参数和结果解读。
- 只核对已有日志可执行 ./run.sh audit。只运行 12 个微基准可执行 ./run.sh micro。
- [作者源码清单](data/code.json)、[测试集清单](data/inputs.json)和[作者逐项标注](data/benchmark.json)对应固定提交。首次运行自动获取原始材料。读取脚本时不执行其中的 CMake 命令。
- [微基准](tests)、[分析程序](measure.py)、[扩展实验](extensions.py)、[MATLAB 制图](matlab/draw.m)、[图表](rendered)和两轮日志直接存放于仓库。
- [文献和软件来源](SOURCES.md)列出原论文、公开实现、测试集和外部依赖。

## 复查结果

作者报告检出 155 项，召回率为 97.48%。公开版本含 37 个目录入口和 159 个文件、行号、类别三元组。两轮项目分析均发出 161 条告警，匹配 154 条标注（96.86%）。5 条标注未匹配，另有 7 条告警不在标注中。多出告警不等同于确认为误报。

| 内容 | 可复查材料 |
|---|---|
| 原论文实验 | [会议摘要](https://2026.splashcon.org/details/oopsla-2026/19/CMakeSonar-A-Static-Approach-to-Detecting-CMake-Bugs-with-a-Fine-Grained-Type-System)和[报告数值](data/paper.csv) |
| 项目复现 | [第一轮](reference/runs.csv)、[第二轮](repeat/runs.csv)、[各入口汇总](reference/projects.csv) |
| 文件读取与命中 | [前端读取记录](reference/visited.csv)、[逐项比对](reference/locations.csv)、[类别汇总](reference/counts.csv) |
| 检查器对照 | [行级结果](reference/overlap.csv)、[规则记录](reference/other.csv)、[异常文件](reference/errors.csv) |
| 局部对照 | [独立脚本](reference/single-files.csv)、[微基准](reference/micro.csv)、[改变输入后的日志](reference/variations) |
| 资源开销 | [新目录完整运行记录](reference/end-to-end.log)及[运行环境](reference/system.txt) |
| 图表重建 | [MATLAB R2025b 工作流](https://github.com/jingjunwei11/cmake-static-replication/actions/runs/50621878867)和[表格核对程序](check_tables.py) |

16 GiB 内存的 ARM64 Mac 上，CMakeSonar 两轮项目分析分别用时 107.79、99.32 秒。新目录的一键试验复用已下载的基准压缩包，耗时 118.92 秒，最大常驻内存约 248 MiB。时间随机器、文件系统及网络变化。
