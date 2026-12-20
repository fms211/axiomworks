# AxiomWorks 本地发行

当前版本为 `1.0.0-alpha.1`。以根目录 VERSION、原生插件和兼容清单为同一版本。构建工具只将经过选择的文件写入版本目录。安装演练、缓存、测试私有记录和当前用户的笔记保持在该清单之外。

## 候选内容检查

在源码根目录依次完成以下步骤。

1. 用 `python tools/aw.py verify` 验证清单、链接、角色和离线行为。查看 [独立读者记录](../evals/reader.zh-CN.md)，复核本轮评审中仍缺少的证据。
2. 在独立目录用 `python installer/install.py install --home .local/sandbox` 演练安装。如果已有受管版本，先查看 `status`，再按需要用 `upgrade`。在支持相关本地协议的 Codex 客户端执行 `python tools/check_codex.py --home .local/sandbox`，核对插件和独立安装各 19 项。
3. 审阅 `distribution/files.txt`，对照文件是否有权纳入发行包。补充新文件时显式列入清单。用 `python tools/package.py` 生成本地发行副本。目标目录存在时用 `--out .local/another-candidate` 指定新的目录。
4. 在另一空目录解压完整包，运行 `python tools/aw.py verify` 和本地安装测试。对照 `SHA256SUMS`、`MANIFEST.json` 与包内文件，用两个浏览器打开评审、计数实验及设备筛选示例。

## 选择下载件

- 完整源码包包含 10 份 README、双语 PDF、配套工具、测试和示例。从解压后的 `axiomworks` 根目录运行命令。
- Plugin 包以 `plugin.json` 为根，供支持该格式的宿主检查。仓库市场入口在完整包的 `.agents/plugins/marketplace.json`。
- Skills 包保留独立的 19 个技能目录，Agents 包提供 15 个 TOML。安装这两个独立组件时，按维护手册核查命名冲突和目标目录。日常优先选择完整包的安装器。
- Examples 包包括独立教学样例、评审页、到达率实验及网站组件。需要源码命令的步骤使用完整包。

## 版本维护

先在本地记录候选摘要与复评结果。公开发行需另行确认目标账号、许可证、候选提交和对外内容。获准后按准确提交创建带说明的版本标签，准备 Release 草稿，上传并回查附件后发布。新修订使用新版本号。出现中断先核实现有标签、提交与附件，再继续剩余工作。

发布工具对本地文件清单逐一校验并重读压缩包。校验文件确认收到的字节是否匹配发行清单。作者身份和授权情况由独立的发行记录核实。
