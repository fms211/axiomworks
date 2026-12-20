![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks 帮助你在 Codex 中对照源码、硬件规格和教学目标，写出读者能照着做、审阅人能逐项核实的文档。适用于软硬件开发、机器人教学、API 和 SDK。

当前版本从本地 `axiomworks` 源码目录运行。离线示例只需 Python 3.11+ 和标准库，无需账号或凭据。

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## 在项目里试一次

在仓库根目录依次运行以下命令。示例使用虚构的传感器 SDK。

```sh
python tools/aw.py doctor
python tools/aw.py plan "核对 SDK 快速入门里第一次读取数据的步骤" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` 检查环境。`plan` 在本地生成一章的工作计划，把计划和资料交给 Codex 后再开始执行。运行 `demo` 后打开 `output/demo/review.html` 查看审阅页，用 `verify` 检查仓库。

`demo` 固定读取 [Kestrel 评审样例](examples/review.json)。选择一条问题、添加批注，点击**导出决策**保存 JSON 文件。

![离线评审中心 · 中文界面](assets/review.png)

**本地示例** · [频率实验](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [双语组件示例](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [维护指南](CONTRIBUTING.md)

## 从哪种任务开始

| 场景 | 可以直接发给 Codex 的任务 |
| --- | --- |
| **S1** 从头新建 | `$axiomworks 根据模拟传感器的规格写一节实验课，给出一次读数的预期结果和一个连接失败练习。` |
| **S2** 扩展产品系列 | `$axiomworks 比较两版教学板的资料，共用步骤只写一次，单独说明 B 版需要的转接器。` |
| **S3** 优化现有内容 | `$axiomworks 对照 SDK 源码检查快速入门，只修改首次读数这一节，每处修正都标明依据。` |

只核对 SDK 示例时，可以直接使用 `$sdk-documentation-expert 根据指定版本源码检查示例的导入路径和返回类型，列出待实测步骤。`

| 选项 | 可选范围 |
| --- | --- |
| 协作 | **I** 共同编写 · **II** 分阶段确认 · **III** 在约定范围内自主完成 |
| 研究 | **A** 按需查证 · **B** 选取代表性资料 · **C** 深入研究 |
| 技术依据 | **T1** 资料 · **T2** 源码 · **T3** 交付物与获准的验证 |
| 写作 | **W1** 排版 · **W2** 润色 · **W3** 细化 · **W4** 重构 · **W5** 重新研发 |
| 视觉 | **V1** 标注 · **V2** 工程图 · **V3** 动图 · **V4** 交互 · **V5** 仿真 |

## 团队怎样协作

主技能 `$axiomworks`（CORE）按需调用六组共 18 个子技能。16 个岗位包括 A00 主负责人和 A01-A15 专家。A14 以目标读者的身份试读，A15 负责终审。实际并发数量由宿主环境决定。

| 组别 | 常见产出 |
| --- | --- |
| A · 研究 | 逐条关联版本、结论和出处的资料清单 |
| B · 工程 | 核对过的函数签名、接口和硬件约束 |
| C · 写作与教学 | 操作步骤、练习和预期结果 |
| D · 图解与前端 | 标注图或可交互的说明页 |
| E · 质量 | 读者试操作记录与待回归问题 |
| F · 知识、交付与汇报 | 审定稿、变更摘要和入库记录 |

## 在 Codex 中安装

### 沙盒演练

先检查计划中的路径，再安装到独立目录并核对状态。

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

完整独立安装成功后，状态中应有以下两行，两个组的冲突数均为零。

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

以下操作可分开演练。回退需要已有的历史版本。版本和内容相同时，重复执行 `upgrade` 不会生成新的回退记录。

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### 个人安装

省略 `--home` 即使用当前用户主目录。默认将 19 个技能放入 `~/.agents/skills/`，将 15 个专家角色放入 `~/.codex/agents/`。先看计划，再安装。

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### 本地插件安装

技能在独立安装与插件安装中任选一种。使用支持插件的 Codex CLI 注册[本地插件目录](.agents/plugins/marketplace.json)，然后安装插件，单独补装角色。

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

独立安装使用 `$axiomworks` 或 `$sdk-documentation-expert`。插件安装后可在选择器中查找 **AxiomWorks**，也可直接用 `$axiomworks:axiomworks` 或 `$axiomworks:sdk-documentation-expert`。

## 首次调用

在 Codex 中新开任务，说明输入路径、产品版本、目标读者、允许改动的范围和验收条件。下面以独立技能为例。

> $axiomworks 根据 examples/mica/request.md 比较两个版本，解释首次读数为什么相差十倍，给出一条验证修正结果的命令。

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## 验收与入库

1. 让 A14 从初始环境按文档操作，逐项记录环境、预期、实际结果和证据。
2. 让 A15 复核版本冲突和未解决的问题。修订后重跑受影响的示例和 `python tools/aw.py verify`。离线演练覆盖示例数据，实机测试单独记录。
3. 将审定稿、资料来源、验证记录和版本一并归档。思源笔记（SiYuan）按需接入，由指定人员开启真实读写，确认目标和权限，写入后回读核对。写入和发布都须获得授权。

## 更新、回退与卸载

操作前先查 `status`。更新时进入目标版本的源码目录，检查 `plan` 后选 `upgrade`。恢复旧版用 `rollback`，移除安装用 `uninstall`。每次只执行需要的命令。

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

每次变更后复查 `status`，再新开 Codex 任务。插件更新时在 Codex 刷新本地来源并重新安装，移除用 `codex plugin remove axiomworks@axiomworks-local`。维护单独安装的角色时加上 `--only agents`。
