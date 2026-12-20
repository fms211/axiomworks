# Reed · 先读板号，再查接口

先从产品交付记录取得板号，再用板号核对装配清单。两种产品随附的软件都是 3.0，选型键为板号。

| 板号 | 接口代号 | 适配方式 | 对应套件 |
| --- | --- | --- | --- |
| RD-A | H1 | Direct | Starter |
| RD-B | J2 | Bridge-2 | Plus |

在本地项目目录中执行 `python examples/reed/lookup.py RD-B`。结果应为 `RD-B / J2 / Bridge-2 / Plus`。去掉板号或输入未知板号后返回 `UNRESOLVED`，请补齐交付清单及硬件修订图。此清单仅用于离线选型。接线与电气参数需要另查对应修订的连接器图纸。
