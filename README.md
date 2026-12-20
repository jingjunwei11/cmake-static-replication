# CMake 构建脚本静态分析复现实验

复现 [OOPSLA 2026 CMakeSonar](https://doi.org/10.1145/3798218) 的公开标注实验，另用 Tree-sitter、CMake-Lint 和 cmakelint 比较不同检查器的行级告警。真实工程只读取构建脚本，不配置或编译被分析的项目。

执行 ./run.sh 复跑整套实验，./run.sh micro 只做微基准，./run.sh audit 离线检查已有结果。数据在 reference 和 repeat 中。
