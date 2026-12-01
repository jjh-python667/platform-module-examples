# 平台工程示例

我从自己维护的平台里选了两个可独立运行的模块，整理成中文示例，供学习和对照实现。示例使用合成数据，适合在本地逐步检查输出。

## 动态能力雷达

`radar/` 包含固定 `320 × 320` 坐标系的雷达投影，以及一份用模拟样本演示七维逐步升到十维的脚本。待激活维度单独列出，待复验维度保留原位置，比较快照时缺失的分数保留为 `null`。

需要 Node.js 22.18 或更新版本。在仓库根目录运行：

```sh
node radar/demo.mjs
node --test radar/*.test.mjs
```

脚本依次输出七维、八维、九维和十维。演示门槛写在脚本里，便于修改样本数、观察投影如何变化。

## 后端构建指纹

`fingerprint/` 用 Git 提交前缀和选定源码的相对路径、原始字节计算可重复的构建标识。这个示例包括对已选目录下未跟踪源码、换行符变化和忽略目录的测试。

需要 Python 3.11 或更新版本。可选用 Git 提供提交前缀。在仓库根目录运行：

```sh
python fingerprint/backend_fingerprint.py /path/to/checkout
python -B -m unittest discover -s fingerprint -v
```

将示例路径换成自己的代码仓根目录。指纹函数扫描 `core/`、`orchestrator/`、`worker/`、`tools/`、`guest_agent/` 和 `services/` 下的 Python、SQL 文件，以及根目录的 Python、SQL 和 VBS 文件。验证工作区是否干净和服务实际从哪里启动，需要调用方分别检查。

这份示例在 AI 辅助下整理并用本地测试复核。
