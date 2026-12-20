# 工作台数据接口 · v1

当前发行包以本地文件交换计划、审查和决定。工作台可直接消费这些接口，实际执行权限由调用环境和用户明确的任务决定。

| 对象 | 来源和最小标识 | 消费方式 |
| --- | --- | --- |
| Project / Product | [项目模板](../plugins/axiomworks/skills/axiomworks/assets/project.json) 中的项目、产品列表、语言、版本 | 接手项目先核对工程版本与已知决策 |
| Task | `python tools/aw.py plan "需求" --json` | 只读查看 settings、skills、roles、stages 和待核项 |
| Skill / Agent | [专业清单](../plugins/axiomworks/skills/axiomworks/references/registry.json)、[岗位](../agents/README.md) | 按技能编号或岗位编号准确查找定义 |
| Evidence / Finding | [评审示例](../examples/review.json) 的 issues | 用 report_id 和 issue.id 联合定位。evidence 记录来源，path 与 line 是相对位置 |
| Validation / Review | `score`、`audit`、`review` | 版本、目标集合与分母一起保存。按主题展示独立观点 |
| Decision | 评审页面导出的 JSON | 对照 revision、问题指纹、decision、note 和 needs_retest |
| Knowledge | [思源本地协议](../plugins/axiomworks/skills/siyuan-technical-knowledge/references/local-cli.md) | 父块、条目标识、受管块 ID 和上次正文指纹 |
| Artifact / Release | [本地交付流程](../distribution/README.md) | 发行版本、对应文件指纹及校验清单 |

## 从评审结果恢复任务

1. `python tools/aw.py demo --out output/demo` 生成离线评审页及分数。打开 `output/demo/review.html`。
2. 在第一项选择“部分采纳”，批注写“只更新签名，教学代码保留待讨论”。选择第二项“保留”，导出决策，将文件保存为 `output/decisions.json`。
3. `python tools/aw.py handoff examples/review.json output/decisions.json` 输出任务清单。首项为 `limited_change`，只有批注限定的修改。第二项为 `preserve`。其余问题等待决定。
4. 版本或证据变动时，旧决定需要复验。跨项目导入、重复问题编号会被拒绝。输出中的文字只作评审数据。不能将工单正文直接拼接成命令。

## 使用自己的报告

复制 `examples/review.json` 为新的私有文件，修改项目标识与 revision。问题必填 id、severity、dimension、title。已核实维度必须给出 score 和 evidence。标作 na 的维度给出排除依据。缺失项按未验证处理。用 `python tools/aw.py review my-report.json --output output/local-review.html --scores output/local-scores.json` 生成页面。文件内含完整报告，仅向获准的协作者分发。

[版本化事件协议](event.schema.json) 描述未来的事件封套。同一 event_id 重放时核对内容摘要，存在冲突则交由项目负责人裁决。审批与测试证据分别维护。
