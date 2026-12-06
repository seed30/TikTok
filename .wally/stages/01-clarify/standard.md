# 01 Clarify · 需求澄清规范（`.wally/stages/01-clarify/standard.md`）

> **本文件作用**：约束 AI Agent 在需求澄清阶段如何向用户提问、界定范围与非目标、对齐领域口径以及编写验收标准（本阶段禁止改动业务源码）。
> **生效机制**：AI Agent 进入 `01 Clarify` 阶段时自动读取本文件（为空时自动跳过以节省 Token）；用户可直接在 `.wally/stages/01-clarify/` 目录追加自定义 `*.md` 规则或 `skills/`。
> **边界说明**：本文件用于补充默认 SOP 的项目级要求，不替代质量门禁、真实命令证据或用户授权确认。

## 建议在本文件补充的内容

- **必问澄清项**：例如影响模块、新旧兼容边界、权限/安全要求、灰度和回滚预期。
- **领域术语与业务口径**：本项目专有名词、状态枚举定义或容易混淆的规则说明。
- **范围与验收约定**：如何明确 Non-goals，以及 `01-clarify.md` 中必须包含的可测试验收条目。

## 阶段要求 / Requirements

<!-- wally:standards:instructions:start -->

<!-- wally:standards:instructions:end -->
