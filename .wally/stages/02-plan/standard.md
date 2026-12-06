# 02 Plan · 方案设计规范（`.wally/stages/02-plan/standard.md`）

> **本文件作用**：约束 AI Agent 在方案设计阶段的架构边界、改动范围评估、兼容性/迁移分析、测试设计与回滚预案。
> **生效机制**：AI Agent 进入 `02 Plan` 阶段时自动读取本文件（为空时自动跳过以节省 Token）；用户可直接在 `.wally/stages/02-plan/` 目录追加自定义 `*.md` 规则或 `skills/`。
> **边界说明**：本文件用于补充默认 SOP 的项目级要求，不替代质量门禁、真实命令证据或用户授权确认。

## 建议在本文件补充的内容

- **架构与目录约束**：分层原则、禁止越权修改的核心模块、需复用的公共组件或接口契约。
- **兼容性与风险评估**：数据库变更、协议前后兼容、多仓联动与性能影响检查点。
- **测试与回滚设计**：要求在 `02-plan.md` 中列明关键 UT/IT 用例清单及可执行的回滚步骤。

## 阶段要求 / Requirements

<!-- wally:standards:instructions:start -->

<!-- wally:standards:instructions:end -->
