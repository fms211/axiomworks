# 岗位与协作

主会话 A00 读取 [团队协作规范](../plugins/axiomworks/skills/axiomworks/references/team.md) 和[岗位档案](../plugins/axiomworks/skills/axiomworks/references/roles.json)，根据实际能力、用户指令及并发资源按需委派。子任务可以直接由专业 Skill 支持。职责描述中的操作权限遵循父任务。

| 岗位 | 专业 | 负责能力 |
| --- | --- | --- |
| A00 | 技术总负责人 | CORE / F02 / F03 |
| A01 | [产品技术研究工程师](codex/aw-product-researcher.toml) | A01 / B02 |
| A02 | [高级 SDK 研发工程师](codex/aw-sdk-engineer.toml) | B01 / B03 |
| A03 | [硬件与系统工程师](codex/aw-hardware-engineer.toml) | B02 / A01 |
| A04 | [通信与协议工程师](codex/aw-protocol-engineer.toml) | B03 / B01 |
| A05 | [技术文档架构师](codex/aw-documentation-architect.toml) | C01 / A03 |
| A06 | [高级技术文档工程师](codex/aw-technical-writer.toml) | C02 / C03 |
| A07 | [开发者体验工程师](codex/aw-developer-experience.toml) | A03 / E01 |
| A08 | [技术原理可视化工程师](codex/aw-visualization-engineer.toml) | D01 / B03 |
| A09 | [文档网站前端工程师](codex/aw-frontend-engineer.toml) | D02 / C03 |
| A10 | [技术质量与验证工程师](codex/aw-quality-engineer.toml) | E02 / E01 / E03 |
| A11 | [行业与竞品研究分析师](codex/aw-industry-researcher.toml) | A02 / A03 |
| A12 | [技术知识管理工程师](codex/aw-knowledge-engineer.toml) | F01 / F03 |
| A13 | [技术教育与实验课程研发工程师](codex/aw-education-engineer.toml) | C04 / D01 |
| A14 | [读者模拟工程师](codex/aw-reader.toml) | A03 / E01 |
| A15 | [首席技术评审官](codex/aw-chief-reviewer.toml) | E02 / E03 / F02 |

在源码根目录运行 `python tools/sync_roles.py --check` 检测偏差。确认岗位职责变更后运行 `python tools/sync_roles.py` 生成全部 TOML，再重新打包。岗位档案包含研究入口、质疑角度和结果格式，私有项目知识由用户指定的知识库提供。

跨专业评审先各自调研，再交换影响结论的证据。A14 使用读者能获得的材料。A15 从已确认的范围和候选交付物独立验收。将独立试读、单人自审及实际用户访谈明确区分。
