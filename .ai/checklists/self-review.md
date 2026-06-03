# AI Self-Review Checklist

AI 生成或修改 Android 代码后，必须用本清单自查。

## Context

- 是否阅读 `AGENTS.md`？
- 是否阅读相关 rules 和 references？
- 是否在编辑前检查 existing source 和 tests？
- 是否遵守用户或项目文档里的 negation words？

## Architecture

- Module dependencies 是否符合 `.ai/references/module-map.md`？
- UI 是否仍然不包含 business rules 和 direct data source calls？
- Repository、mapper boundaries 是否保持清晰？
- 是否避免 unrelated refactor？

## Behavior

- 是否处理 loading、empty、error、success states？
- 相关场景是否处理 retry、cancellation、permission states？
- Stateful flows 是否考虑 configuration changes 和 process death？
- Navigation 或 one-time effect 是否 deterministic？

## Quality

- 命名是否符合 project rules？
- Errors 是否通过项目认可机制映射？
- Logs 是否 privacy-safe？
- 是否避免 invent APIs、fields、routes、analytics events、resources？

## Tests and Verification

- 行为变化是否 add/update tests？
- 是否运行 relevant commands，或说明为什么没运行？
- 最终回复是否包含 verification output？
- 是否说明 residual risk？

## Knowledge Update

- `module-map.md` 是否需要更新？
- `api-contracts.md` 是否需要更新？
- `conventions.md` 是否需要新增 pattern 或 anti-pattern？

