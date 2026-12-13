# AI Self-Review Checklist

AI 生成或修改 Android 代码后，必须用本清单自查。

## Context

- 是否阅读 `AGENTS.md`？
- 是否阅读相关 rules 和 references？
- 是否在编辑前检查 existing source 和 tests？
- 是否遵守用户或项目文档里的 negation words？

## Architecture

- Module dependencies 是否符合 `.ai/project/references/module-map.md`？
- UI 是否仍然不包含 business rules 和 direct data source calls？
- Repository、mapper boundaries 是否保持清晰？
- 是否避免 unrelated refactor？

## Package Structure

对照 `.ai/project/references/package-structure.md` 自查。

- 本次所有新增文件是否都落在同一个 feature root 内？
- 是否有文件被放进 layer-first 顶层目录，而不是 feature 内部？
- 每个新类型是否显式声明了可见性？非 `api` 层是否都是 `internal` 或 `private`？
- 是否新增了 `public` 符号？如果有，是否属于 Public Surface 白名单并已登记？
- 是否出现 `:feature:a:impl -> :feature:b:impl` 依赖，或直接 import 其他 feature 的 internal 类型？
- 跨 feature 通信是否只使用了 route 契约、`api` 能力接口 + DI、`:core:*` 下沉、应用级事件这四种方式？
- 是否往 `:core:*` 放了带 feature 名的类型？
- 下沉到 `:core:*` 的代码是否真的有 2 个以上现存调用方？是否存在提前抽象？
- 是否新增了 `utils`、`common`、`helper`、`base`、`manager` 这类无职责包？
- feature 资源是否带 feature 前缀，私有资源是否留在 feature 内？
- 现在删除这个 feature，是否等于删除一个目录加移除一处注册？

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

## Obfuscation / 混淆安全

对照 `.ai/project/references/obfuscation.md` 自查（项目开启 `minifyEnabled` 时必查）：

- 新增/修改的序列化模型（DTO/Entity/SDK/UI Model）是否都有显式命名注解（`@SerializedName` / `@SerialName` / `@JsonClass`）？
- 通过反射、序列化、Intent/Bundle、manifest 组件、DI 容器、JNI、WebView 按名访问的类/方法/字段，是否加了 `@Keep` 或 `-keep`？
- 是否存在用类名/方法名/字段名做运行时逻辑（如 `Class.forName`、`when(obj::class.simpleName)`、按字段名反射取值）？
- Room 的 `@Entity`/`@Dao`/数据库类、ViewModel、Worker、ContentProvider、自定义 View、Koin 注入类是否按名实例化且已 `@Keep`？
- JNI `native` 方法类、WebView `@JavascriptInterface` 方法是否保留原名？
- `shrinkResources true` 时，按名引用的资源是否用 `res/raw/keep.xml` 或 `tools:keep` 保留？
- 是否在 `assembleRelease`/`bundleRelease` 构建下验证过（或已提示用户验证 release 包）？

## Code Generation / 代码生成约束

对照 `.ai/rules/common-rules.md` 的「Code Generation / 代码生成约束」自查（**仅针对本次新生成的代码**）：

- 本次新生成的单个类是否超过 1000 行？
- 若接近或超过 1000 行，是否已优先通过拆分、设计模式解耦、单一职责原则（SRP）来收敛规模，而非堆成单一大类？
- 若确有必要突破 1000 行限制，是否已主动停止并询问用户、由用户决策允许？AI 不得自行跳过该限制。
- 本检查不适用于对已有代码的修改/扩展：既有大文件不要求拆小，也不因已超 1000 行而触发询问。

## Tests and Verification

- 行为变化是否 add/update tests？
- 是否运行 relevant commands，或说明为什么没运行？
- 最终回复是否包含 verification output？
- 是否说明 residual risk？

## Knowledge Update

- `module-map.md` 是否需要更新？
- `api-contracts.md` 是否需要更新？
- `conventions.md` 是否需要新增 pattern 或 anti-pattern？

