# 读者试读记录

一名独立的 A14 模拟读者先读各题的 `request.md`、题面直链和相关技能资料，提交三份答案后才打开各题的 `guide.md`。第二轮在 Windows x64、Python 3.11.9 上从 AxiomWorks 源码根目录运行命令。以下观察来自本地教学样例。

## Mica · 读数为什么缩小十倍

首轮按 SDK 迁移任务处理，假定两类读者是维护 A 版应用的人和直接使用 B 版的人。A 版返回 235 个计数，每计数 0.1 °C，应用除以 10 得到 23.5 °C。升级后移除这次换算，否则屏幕会显示 2.35 °C。新用户可直接调用 `Sensor().temperature(unit="C")`，省略单位时也返回摄氏度。[题面](../examples/mica/request.md) · [A 版](../examples/mica/before/mica.py) · [B 版](../examples/mica/after/mica.py)

```sh
python -B examples/mica/verify.py
python -B tools/aw.py sdk examples/mica/after --old examples/mica/before --docs examples/mica/guide.md
```

初测输出 `A = 23.5 C, B = 23.5 C`。索引显示返回类型由 `int` 变为 `float`，新增仅限关键字的 `unit`。另测 `unit="F"` 返回 74.3，`unit="K"` 抛出 `ValueError: Choose C or F`。初版指南首段被标为 `syntax_ok`，单独复制却报 `NameError: name 'sensor_a' is not defined`。[迁移指南](../examples/mica/guide.md)

**复验**　要求整段可复制运行，并能重现错误换算。从修订后的指南提取整段代码，在根目录运行得到 `23.5 23.5`。把 B 版读数再除以 10 得到 2.35，移除这步恢复到 23.5。把 B 版单位改成 `F` 后输出 `23.5 74.3`，按练习要求将第二个数值记为 74.3 °F。

## Orbit · 收到 202 后何时下载

首轮按异步 API 处理。202 表示已受理。按 `key` 跟踪任务，`QUEUED` 和 `PROCESSING` 时继续等，`COMPLETE` 且 `artifact` 有值时才获取产物。用 `key` 和 `sequence` 识别重复投递。遇到 `FAILED` 记录原因并停止等待。记录结束仍无终态时，保留任务标识和最近状态供复查。[题面](../examples/orbit/request.md) · [模拟事件](../examples/orbit/events.json)

```sh
python -B examples/orbit/replay.py
```

初测得到 `a READY demo.csv`、`b ERROR COLUMN_UNAVAILABLE`、`c PENDING`。为核对重复投递，逐条记录回放函数访问的序号。任务 a 有四条事件，初版读到 1、2、3 就返回，末条重复的 3 未进入处理逻辑。样本也没有给出提交响应体或进度查询地址。[操作指南](../examples/orbit/guide.md) · [回放程序](../examples/orbit/replay.py)

**复验**　要求回放读完全部事件，重复投递只产生一次获取产物的决定。修订后的指南明确从离线记录读取 `key`。任务 a 实际访问序号为 `[1, 2, 3, 3]`，`list(terminal_events(job))` 仅含一项 `READY demo.csv`。任务 b 保留错误码，任务 c 保持待确认。另给任务 a 追加产物名为 `another.csv` 的完成事件，分别使用序号 3 和 4，回放依次报告同序号内容冲突、同一任务终态冲突。

## Reed · 用板号查适配件

首轮按硬件修订查表。两个修订的软件都是 3.0，按完整 `board` 唯一匹配后横读同一行。板号缺失、未知或出现多条匹配时，先补齐对应修订的资料再选型。[题面](../examples/reed/request.md) · [装配清单](../examples/reed/parts.csv)

```sh
python -B examples/reed/lookup.py RD-A
python -B examples/reed/lookup.py RD-B
python -B examples/reed/lookup.py
python -B examples/reed/lookup.py 3.0
python -B examples/reed/lookup.py RD-C
```

初测前两条分别输出 `RD-A / H1 / Direct / Starter` 和 `RD-B / J2 / Bridge-2 / Plus`，后三条均为 `UNRESOLVED`。初版指南让读者查找板上印刷的修订号，清单仅列出板号、软件、接口、适配方式和套件，无法据此定位板号印刷位置。[选型指南](../examples/reed/guide.md)

**复验**　要求两个已知板号返回对应组合，后三种输入提示待核实。修订后 5 种输入均符合预期，指南已把板号来源改为交付记录，并说明资料缺失时应补齐对应修订图纸。查表结论限于装配清单所列字段。
