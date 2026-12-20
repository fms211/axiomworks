# AxiomWorks 用户手册

从一条模拟读数开始，完成资料核对、文档编写、评审和交付。

## 第一次本地演练

准备一个完整的 axiomworks 源码目录和 Python 3.11 或更高版本。运行时只用标准库。以下步骤都在仓库根目录执行，无需账号或凭据。

### 先看一次完整输出

```sh
python --version
python tools/aw.py doctor
python tools/aw.py plan "SDK" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

| 命令 | 检查结果 |
| --- | --- |
| doctor | 核对 Python 版本、19 个技能、15 个角色及本地工具的可用性。 |
| plan | 检查场景 S3、单章范围和协作模式 I。读完建议岗位及工作步骤，再决定交给谁执行。 |
| demo | 固定读取 `examples/review.json`。打开 `output/demo/review.html`，批注一条问题，点击“导出决策”保存 JSON。 |
| verify | 记录失败项、运行目录和版本，便于按原条件复查。 |

### 把计划交给 Codex

`plan` 只在本地生成建议。把需求、资料路径与计划一起放进新的 Codex 任务。例如，把下一段交给已安装的主技能，先取得一份可以讨论的修订稿。

> $axiomworks 对照 examples/mica/request.md 中两个版本的源码，先讨论首次读数为什么相差十倍，列出代码依据、建议改法和复验命令。

### 本手册使用的样例

下文使用 `examples/mica` 中的教学传感器。A 版按每单位 0.1 °C 返回整数 235，B 版直接返回摄氏温度。两版都应显示 23.5 °C。审阅页另用 Kestrel 示例演示如何处理问题。

## 安装与首次调用

先在单独的目录中检查将写到哪些位置。要在个人 Codex 中使用，从独立技能和本地插件两种安装方式中选一种。

### 在沙盒中试装

```sh
python installer/install.py plan --home .local/sandbox
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

`--home` 指向本次安装的主目录。完整安装后 `status` 应显示技能 `managed 19`、角色 `managed 15`，两组都是 `conflicts 0`。演练时沿用同一目录。

### 个人安装独立技能

```sh
python installer/install.py plan
python installer/install.py install
python installer/install.py status
```

省略 `--home` 时使用当前用户主目录。默认将 19 个技能放进 `~/.agents/skills/`，15 个专家角色放进 `~/.codex/agents/`。主负责人 A00 由当前会话承担。

### 通过本地插件安装

在支持插件的 Codex CLI 中，从包含 `.agents/plugins/marketplace.json` 的仓库根目录注册本地来源。插件提供技能，最后一条命令只补装角色。

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

### 验证入口

新开 Codex 任务。独立技能用 `$axiomworks` 或 `$sdk-documentation-expert`。插件方式可在选择器中找 AxiomWorks，或输入 `$axiomworks:axiomworks` 或 `$axiomworks:sdk-documentation-expert`。说明读者、版本、路径、范围与验收条件。

## 选择场景、范围与工作深度

从用户要完成的动作出发。先定交付范围，再选研究深度、写作幅度和确认时机。每项参数都能单独指定。

| 选择 | 判断方法 |
| --- | --- |
| 场景 | S1 从头新建。S2 使用已有产品作为基线扩展系列。S3 围绕既有内容中的具体问题改进。 |
| 协作 | I 先交讨论稿和依据。II 分阶段交付并集中确认。III 在已确认范围内自主完成并验证。 |
| 研究 | A 针对疑点查证。B 选有代表性的资料交叉核对。C 深入比较多个来源，说明冲突与取舍。 |
| 技术 | T1 核对资料。T2 追踪源码。T3 核对交付物并做获准的验证。 |
| 写作 | W1 排版，W2 润色，W3 补足细节，W4 重构内容，W5 从研究开始重新研发。 |
| 视觉 | V1 标注，V2 工程图，V3 动图，V4 交互，V5 仿真。按需加 `--visual V2` 等参数。 |

### 用范围限定改动

`--scope` 可取 `point` 单点、`section` 小节、`chapter` 一章、`topic` 专题、`product` 整个产品、`family` 产品系列或 `site` 全站。单点改动牵涉其他页面时，先列出受影响的位置和原因。

```sh
python tools/aw.py plan "SDK reader test" --scenario S3 --scope section --mode I --technical T2 --json
```

### 怎样检查计划

核对 JSON 的 `settings`、`skills`、`roles` 和 `stages`。可加 `--team review` 安排联合评审、`--review center` 选择评审页、`--knowledge proposal` 起草入库提案。`execution` 为 `proposal_only` 表示这是本地建议。

> 例如，手里只有接口说明时先做 T1。拿到对应标签的源码后再做 T2。需要记录运行结果时，把交付包、可用环境与允许的操作写进 T3 任务。

## 多专业团队怎样分工

主技能 CORE 负责选用六组共 18 个子技能。岗位决定谁负责交付，技能决定怎样完成工作。例如，技能 B01 对应 SDK 文档，由岗位 A02 负责。

| 专业组 | 工作交接 |
| --- | --- |
| A 研究 | A01 查产品能力，A11 比较代表性资料，A07 找出开发者最容易卡住的一步。输出带版本的证据表。 |
| B 工程 | A02 查 SDK 实现，A03 查硬件约束，A04 查协议字段。把每个数值从原始数据追到最终显示。 |
| C 写作与教学 | A05 组织阅读路径，A06 编写和本地化，A13 将操作改成可验收的练习。交付样章与练习答案。 |
| D 图解与前端 | A08 解释单位换算和数据流，A09 检查网页、导航和交互。附静态读法供打印时使用。 |
| E 质量 | A10 汇总检查证据与复现条件。A14 独立试读。A15 根据约定范围和候选交付物终审。 |
| F 知识与交付 | A12 整理来源和知识条目，A00 汇总交付范围、验证结果、版本变化与未决问题。 |

### 给每个岗位一个可核对的问题

让 A02 说明 `temperature()` 返回什么单位，让 A04 解释协议字段的单位。两者不同，先核实 SDK 是否做过换算，再让 A06 修改读者说明。A14 只看读者能够取得的材料。

### 让结论可复核

在同一份记录中写明资料版本、文件位置、观察结果和负责岗位。遇到分歧，保留双方证据与解决分歧所需的下一次验证。先确定单位，再定稿示例与配图。

> A00 根据任务授权和宿主可用并发安排执行。岗位可以按顺序完成。记录实际参加的岗位、独立试读和自查情况，便于终审核实。

## S1 从一节实验课开始

新手的第一个目标是解释一条读数。给出已知输入、可运行的最小操作和判断成功的依据，再扩展到完整教程。

> $axiomworks 按 S1、II、T1、W5 设计 Mica A 模拟实验。学生会运行 Python，第一次接触传感器。先交一节课和答案，等教师确认单位与异常练习后再扩展。

### 先约定输入与结果

A 版样本为 235，每单位代表 0.1 °C。本节另设两个模拟输入，`None` 表示超时，0 表示零度。请学生说明何时能记录读数、何时需要重试。

### 让学生亲自跑一次

在终端逐行运行。第一条演示正常读数，第二条模拟超时，第三条处理零值。三个小例子都只使用 Python 内置功能。

```sh
python -c "x=235; print('timeout' if x is None else x / 10)"
python -c "x=None; print('timeout' if x is None else x / 10)"
python -c "x=0; print('timeout' if x is None else x / 10)"
```

| 输入 | 屏幕预期 | 请学生解释 |
| --- | --- | --- |
| 235 | 23.5 | 乘 0.1 或除 10，结果以摄氏度表示。 |
| None | timeout | 当前没有有效读数，可以检查输入后重试。 |
| 0 | 0.0 | 零度仍是有效数据，应保留在记录中。 |

### 教师怎样验收

请学生把输入改成 181，预测并验证 18.1。再请学生解释为何用 `x is None` 判断超时。若把 0 也判成超时，回到输入约定，给出一组零值和缺失值的对照练习。

> 这组命令验证的是模拟数据的换算与分支。接入真实设备时，另外记录传感器型号、固件、连接方式与获准的测试结果。

## S2 把一款产品扩展为系列

以 Mica A 的实验课为起点，新增直接返回摄氏温度的 Mica B。先做版本差异表，再决定哪些段落可以共用。

> $axiomworks 按 S2、II、T2、W3 扩展 Mica 系列。先对照两个版本的资料与代码，提交差异表、共用章节和各自的首次读数示例，保留 A 版的已有入口。

### 从两条数据路径判断差异

| 核对项 | Mica A | Mica B |
| --- | --- | --- |
| 读数接口 | `temperature()` 返回整数 | `temperature(unit="C")` 返回浮点数 |
| 输入示例 | 235 | 23.5 |
| 处理规则 | 有效值除以 10 | 有效值直接显示 |
| 共用结论 | 显示 23.5 °C | 显示 23.5 °C |
| 单位约定 | 以 0.1 °C 为单位 | 支持 C 和 F，其他单位抛出 ValueError |

### 让读者先选机型

让读者先选版本，再复制相应示例。在仓库根目录运行下列命令。第一条比较两个版本 `Sensor.temperature` 的签名，第二条实际调用两个模拟类。

```sh
python tools/aw.py sdk examples/mica/after --old examples/mica/before --docs examples/mica/guide.md
python examples/mica/verify.py
```

### 维护旧版与新版入口

预期输出为 `A = 23.5 C, B = 23.5 C`。复查 A 的旧地址和图片，再检查 B 的导航、复制内容和各语言版本。将带有“除以 10”的图标为 A 版专用。

> 在验收表中用两行分别记录 A、B。即使最后的温度相同，也要保留原始输入与转换步骤，便于定位重复换算。

## S3 修正已有章节中的错误

读者报告 Mica B 的教程输出 2.35 °C。先复现，再沿着教程、SDK 和协议逐层核对。把修改范围约束在受影响的位置。

> $sdk-documentation-expert 对照 examples/mica/after/mica.py 核对 temperature() 的返回值、单位和异常。只检查快速入门的首次读数，给出原文、依据、建议和复验方法。

### 用最小输入复现

```sh
python -c "print(23.5 / 10)"
python -c "print(23.5)"
```

首行复现错误结果 2.35，次行显示目标结果 23.5。查看 `examples/mica/after/mica.py`，B 版在单位为 C 时返回 23.5。这可以解释为什么需要删掉教程中的第二次换算。

### 写一条可以关闭的问题

| 记录项 | Mica B 示例 |
| --- | --- |
| 位置 | 快速入门 / 第一次读取数据 / 第 2 步。原句为“将读数除以 10”。 |
| 依据 | `Sensor.temperature` 接受关键字参数 unit。B 版返回摄氏或华氏温度，默认单位为 C。 |
| 建议改法 | 使用 `sensor.temperature(unit="C")`，直接以 °C 显示返回值。 |
| 回归 | B 版选择 C 得到 23.5，选择 F 得到 74.3。未知单位触发 ValueError。A 版输入 235 仍得到 23.5。 |

### 复查相关位置

请 A14 从型号入口重新操作，留意示例、图注、复制内容和练习答案。若英文版、共用图或其他章节复用了旧表达，记录路径与影响，按已授权范围修订。

> 只有原始输入和输出时，把 SDK 是否自动换算列为待查事项。获取正确版本的代码或发行包后再更新结论，保留原始复现记录。

## 用图和多语言解释同一个动作

先让读者看懂输入、处理和结果的关系。选择能说明问题的图形，并给打印版保留相同的数值和步骤。

### 按读者的疑问选择表达

| 层级 | 适用问题 | Mica 示例 |
| --- | --- | --- |
| V1 标注 | 单位写在哪里 | 在读数旁标注 °C 和适用型号。 |
| V2 工程图 | 哪一层转换单位 | 标出传感器、SDK、显示端及接口边界。 |
| V3 动图 | 数据先后怎样变化 | 分帧展示请求、收到结果、超时和重试。 |
| V4 交互 | 换机型后为何读数不同 | 切换 A 与 B，逐步查看原始值和最终值。 |
| V5 仿真 | 采样中断会发生什么 | 设定采样间隔和缺失序列，标明仿真假设。 |

### 让两个语言版本对得上

两种语言使用同一版示例、相同输入和验收表。保留 `temperature()`、`unit`、路径、大小写和错误信息。每种语言按当地的表达习惯解释物理量。

| 对象 | 中文页 | English page |
| --- | --- | --- |
| A 版 | 原始值除以 10。 | Divide the raw value by 10. |
| B 版 | 直接显示返回的温度。 | Display the returned temperature. |
| 单位错误 | 请选择摄氏或华氏温度。 | Choose Celsius or Fahrenheit. |

### 检查读者实际使用的页面

在窄屏检查表头和代码换行，用键盘切换机型并复制示例。再打印一页，遮住交互部分，请读者根据文字判断 B 要不要换算。若读者仍需猜测，把型号与单位写到操作步骤旁。

## 从静态站点生成审阅页

用仓库里的 Reed 教学板网站演练一次。`examples/site` 目录含两页 HTML，预设部署在 `/field/`。从板号选择页进入零件页，检查 RD-B 对应的转接器。

### 核对输入和输出

```sh
python tools/aw.py audit examples/site --base /field/ --output output/check.json
python tools/aw.py review output/check.json --output output/check.html
```

本例应检查两页、两个站内链接，发现 0 项问题。换成自己的构建目录和部署前缀即可检查实际项目。可用 `--report-id reed` 固定项目标识，用 `--revision r2` 区分不同轮次。

| 首条命令退出码 | 下一步 |
| --- | --- |
| 0 | 已完成静态检查。打开生成的审阅页，补充读者验证和界面检查。 |
| 1 | 已生成带问题的报告。执行第二条命令，按文件位置和规则逐项定位。 |
| 2 | 检查目录、HTML 编码或输出路径。解决报错后重跑首条命令，确认本轮报告已经生成。 |

### 把静态发现变成可验证的结论

查看首页链接 `/field/parts.html#board-b` 和零件页的标题 ID。若地址与标题不一致，修正源文件后重新构建和检查。对照下列命令的输出核实页面上的适配件。

```sh
python examples/reed/lookup.py RD-B
```

### 记录人工检查范围

预期输出为 `RD-B / J2 / Bridge-2 / Plus`。在预览网站上按原路径进入零件页，核对跳转位置、接口和适配件。保留本轮 JSON、HTML、构建版本和复验截图。

> 初次体验可以直接打开 `output/demo/review.html`。实际项目使用自己的站点和报告，每轮更换输出文件名可以保留历史记录。

## 审阅、批注与回收决策

打开 output/demo/review.html，核对示例为 Kestrel 传感器 SDK 0.9.2。评分与问题均为教学数据。先看影响首次接入的阻断问题。

### 用一条问题练习写批注

点击“阻断问题”筛选 P0 和 P1。选中 KST-101，核对快速入门第 42 行、版本证据和建议。0.9.2 把回调迁移到了通道对象。先选“需验证”，再在批注中记录复验条件。

> 请 A02 用 0.9.2 的头文件检查 channel.onData(reader)，再用 0.8.4 核对旧版示例。分别附上编译结果和环境说明。

### 分数和覆盖率要一起读

评估共 12 个维度。已验证维度按权重计算得分，覆盖率等于已验证权重除以适用权重。演示报告中可核对以下数字。

| 指标 | 结果 | 解读 |
| --- | --- | --- |
| 已验证得分 | 76.74 | 加权总和 6907 除以已验证权重 90。 |
| 验证覆盖率 | 90% | 适用权重为 100。Q09 和 Q12 仍待验证。 |
| 问题 | 5 项 | P1 一项，P2 三项，P3 一项。P1 需优先复验。 |

标为 `na` 的维度需说明原因，并从适用权重扣除。查看 KST-102 时，可以用 2 秒内计数从 121 增至 159 算出实际到达率为 19 Hz，配置应答中的目标值是 20 Hz。

### 把决策交回修订人

点击“导出决策”保存 JSON。新版审阅页选择“导入决策”，确认覆盖数量、跳过的问题和待复验记录。报告标识必须相同。版本或证据变化时，重新核对后再选择决策。

选择“已解决”会记录意见。要更新阻断问题数量，修正文档并复验，随后用新报告重新生成审阅页。

## 回归测试与交付验收

每次修正同时验证原问题、受影响的共用路径和一条应继续正常的旧路径。让下一位审阅人能按记录重现这次判断。

### 给每个结果留一条证据

下面是 Mica 示例的验收设计。实际执行时为每行填写观察值、运行环境、证据位置和结论。未运行的行标为待测。

| 测试入口 | 输入和预期 | 应保存的证据 |
| --- | --- | --- |
| B 版首次读数 | 23.5 得到 23.5 °C | 指定版本输出和对应教程段落 |
| A 版旧教程 | 235 得到 23.5 °C | 旧入口地址和示例输出 |
| B 版华氏温度 | F 得到 74.3 °F | 函数调用与显示单位 |
| B 版未知单位 | K 引发 ValueError | 异常内容和重试方法 |
| 中英文页面 | 切换语言后型号一致 | 两个地址、图例和复制内容 |

### 组织独立试读和终审

A14 从新任务开始，只给目标读者拥有的资料，记录第一处犹豫、实际输入和看到的反馈。A15 对照交付范围、修订差异、未解决问题与验证记录复核。若由同一人完成自查，在记录中写明。

```sh
python tools/aw.py verify
```

该命令检查 AxiomWorks 仓库。项目验收还需复查原问题，记录设备测试的实际条件。API 场景可执行以下回放，检查完成、失败与等待三种状态。

```sh
python examples/orbit/replay.py
```

a 已完成，可读取 demo.csv。b 因列不可用而失败。c 仍在等待，应保留任务号继续查询。

### 交付给下一位同事

把版本、适用机型、交付文件、测试环境、待确认项和恢复方法放在一页交接记录里。发布前确定授权人、目标位置和版本。交付后从读者入口复核文件与版本。

## 知识入库与后续维护

把可复用的工程结论与一次性交付记录关联起来。下次收到同类问题时，先判断旧结论是否适用于当前型号和版本。

### 从本地提案开始

先整理项目名、适用范围、基线版本、决定、证据、问题与交付物。可参考主技能目录下的 `assets/project.json`。默认知识模式为 `proposal`，先由负责人审阅拟新增或修订的内容。

| 条目字段 | Mica 示例 |
| --- | --- |
| 标题和范围 | Mica B / 首次读数单位 / 教学示例第 2 版 |
| 结论 | B 版按摄氏温度返回数据。A 版另按原始值换算。 |
| 证据 | 接口契约、源码版本、示例输入与观察结果。注明哪些来自模拟。 |
| 失效条件 | SDK 改变返回类型、单位或缺失值约定时重新核查。 |
| 负责人 | A12 整理，接口负责人确认，指定复查时间。 |

### 可选的思源笔记接入

用 `$siyuan-technical-knowledge` 整理提案。以下命令在本地生成预览，输出含 `preview` 和 `offline`。指定人员获准开启真实读写后，核对笔记本、路径、可见范围和最新修订。

```sh
python tools/aw.py siyuan demo
```

用 `--key` 标记同一条目。写入前保存旧内容，获准写入并核对预览后才使用 `--apply`。回读正文、引用和版本，保留块 ID 和 `fingerprint`，更新时通过 `--expect` 校验。如果操作中断，先回读确认是否已生效。

### 处理新旧版本冲突

如果条目在拟稿后已被他人修改，先对照最新内容合并差异。保留旧型号适用的结论，附上新版本的生效范围。需要撤回时使用保存的前一版，并回读确认。对外发布另行确认目标和授权。

## 更新、回退和卸载

先确定本次操作针对个人目录还是沙盒目录，再确认管理的是技能、角色还是两者。沿用首次安装的目标和范围参数。

### 核对目标再更新

进入目标版本的源码目录。下例更新沙盒，预览列表后再执行升级。使用个人安装时，去掉命令末尾的 `--home .local/sandbox`。

```sh
python installer/install.py status --home .local/sandbox
python installer/install.py plan --home .local/sandbox
python installer/install.py upgrade --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

若本地已有修改，先备份并核对差异。完成后在新任务中重复一次熟悉的示例，记录安装版本、技能数量和角色数量。

### 需要恢复前一版时

```sh
python installer/install.py rollback --home .local/sandbox
```

所选组需要已有历史版本才能回退。版本和内容相同时，重复升级不会生成新快照。若只变更过角色，给命令加 `--only agents`。运行 `status` 核对恢复结果。

### 需要移除安装时

```sh
python installer/install.py uninstall --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

插件方式更新时，在 Codex 刷新本地来源并重新安装。要移除插件和单独安装的角色，按下面的顺序操作。

```sh
codex plugin remove axiomworks@axiomworks-local
python installer/install.py uninstall --only agents
```

插件角色的状态查询、升级与回退同样使用 `--only agents`。维护后新开任务，让 Codex 重新读取可用技能与角色。

## 排查问题与重建手册

定位故障时，先保存原命令、当前目录、版本、错误文本和最小输入。每次只改变一个条件，再对照旧结果判断问题是否解决。

| 现象 | 检查与恢复 |
| --- | --- |
| 找不到 aw.py | 切回包含 `VERSION` 与 `tools/` 的源码根目录。检查 `python --version` 后重跑 `doctor`。 |
| 新任务找不到技能 | 用 `status` 核对安装目标。沙盒中的技能用于试装。个人安装后新开任务，插件方式另查本地来源与启用状态。 |
| 计划与需求不符 | 用 `--scenario`、`--scope` 和 `--mode` 指明范围，加 `--json` 核对岗位和执行边界。 |
| 安装出现冲突 | `occupied` 指已有同名内容，`modified` 指安装后有更改，`missing` 指文件缺失。保存现有内容，核对目标后处理冲突。 |
| 评审导入失败 | 核对决策 JSON 和报告标识。跨版本导入后检查待复验项。 |
| 仅当前页保存 | 关闭页面前导出决策文件。重新打开同一报告试导入，核对记录数量。 |

### 处理中断的安装

仅在安装器提示中断时，针对原目标执行恢复，再查看状态。示例针对沙盒。

```sh
python installer/install.py recover --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

### 从源码重建手册

编辑 `docs/guide.zh-CN.md` 和 `docs/guide.en.md`。制作 PDF 需要额外安装 ReportLab 4 和可嵌入的字体。默认读取 Windows 字体目录，其他环境可通过 `--help` 指定字体。生成的两份手册位于 `docs/manuals/`。

```sh
python tools/build_manuals.py --help
python tools/build_manuals.py
```
