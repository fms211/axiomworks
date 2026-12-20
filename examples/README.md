# 离线试验材料 · Offline fixtures

以下是独立编写的教学样本。数据为模拟值，适用于本地验收。运行命令以仓库根目录为工作目录。输入、任务和可见结果分别列出，便于独立复查。

| 项目 | 起点与任务 | 核对成果 |
| --- | --- | --- |
| [Mica](mica/request.md) | 两版温度 SDK，S2 | [迁移稿与练习](mica/guide.md) |
| [Orbit](orbit/request.md) | 异步任务查询，S3 | [回放指南](orbit/guide.md) |
| [Reed](reed/request.md) | 板卡适配与选型，S1 | [按板号查适配件](reed/guide.md) |
| [Kestrel](review.json) | 交互评审演练 | `python tools/aw.py demo --out output/demo` |
| [静态站检查](site/index.html) | 页面、图片与锚点 | `python tools/aw.py audit examples/site --base /field/` |

The fixtures are original, local and synthetic. Start with each request. Examine the supplied inputs and draft your own answer before opening the guide. No device or cloud account is required.
