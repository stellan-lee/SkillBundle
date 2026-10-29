# SkillBundle v4.6 — Understand → Deliver

**两种使用路径，一条交付流程，不再生成 Design Doc 或等待设计审批。**

```text
需求清楚 + 要求交付 → 只读检查相关仓库 → Deliver
需求不清楚 + 要求交付 → Chat 澄清 → 自动进入同一条 Deliver
只讨论 → 只读探索与讨论；即使需求清楚，也不自动实现

Deliver = Implement → Test → Verify / Independent Review → Draft PR
```

保留现有两个 Skill 名称：

```text
$deliver-pr 描述要交付的任务
$investigate 描述要讨论或调查的问题
```

原本已经要求交付的任务，澄清后不需要再次输入 `$deliver-pr` 或说 Approved。纯讨论只有在用户明确要求实现后才切换；普通的“OK”不是执行授权。“先别实现”会覆盖之前的交付意图。

根目录 CLI 自带的用户级 `skillbundle/config/AGENTS.md` 同步使用该规则，支持明确的自然语言交付请求，不要求固定命令。Skills 的名称与显式调用元数据保持不变。项目级可以手工合并 `config/AGENTS.md.snippet`，但显式调用两个 Skills 不依赖它。安装不代表授权任务执行。

## Understand：先理解，只读检查

对于现有项目，默认检查相关仓库指令、Git 状态、已有用户改动、相关实现、接口/配置与测试，再判断需求是否清楚。无需全仓审计。必要仓库不可访问时，说明缺失证据并停止交付，不能猜测现状；没有现有仓库的任务不虚构检查步骤。

必须理解 **Goal、Expected Behavior、Scope、Acceptance Criteria**。这些是从对话与代码证据中获得的内部理解，不是让用户填写的模板，也不是需要保存和审批的新文档。

存在关键产品行为、验收预期或范围歧义，就 **STOP**，在 Chat 中澄清。不能先做独立部分、猜默认行为，最后才在 PR 里披露假设。代码结构、函数命名等工程细节由 Codex 自行决定，不应变成用户的需求作业。

Chat 阶段禁止改项目文件、写设计文档、做原型、生成 fixtures、安装依赖、创建分支/提交/PR，以及任何远端写操作。会写缓存或产物的测试/build/复现也不能运行。只委派只读分析，不启动 implementer、test_author 或 workspace-write behavior_verifier。

实现过程中才发现关键歧义，则停止该任务的所有写操作，保留已有和用户的改动，回到 Understand。澄清后若交付意图仍然有效，就自动继续，不重新走审批。

## Deliver：实现并验证实际结果

在需求清楚且具有交付意图后，实现最小可维护改动，运行适用测试和仓库要求的检查，再独立审查完整候选。修复范围内的缺陷后重新测试和审查。`designer` 和 `scope_guard` 仍可用于必要的专项分析，但不是强制阶段，也不要求 Design Doc。

默认同一 worktree 一个写入者；验证和 review 面向稳定候选。reviewer 不自己修复问题，旧候选的 PASS 不用于新候选。重复失败但没有进展时应更换诊断假设或如实说明阻塞，不能无限重复同一尝试。

只创建/更新 Draft PR，不 merge、deploy、release、force-push、rebase、amend、reset 或 clean。移除设计审批不等于开放生产操作、破坏性动作或额外仓库写权限；真实的仓库规则、平台确认与高风险授权仍须遵守。不能伪造复现、测试、独立审查或模型身份。

## 安装与更新

管理脚本要求 Python 3.11+，仅使用标准库；工作流本身不依赖 Python 路由器。安装内容是 2 个 Skills、10 种专职角色及 8 个 `_deep` 配置；加强配置是同一职责的替代选项，不是额外阶段。

从仓库根目录可以使用：

```bash
./skills install engineering --user
./skills update engineering --user --dry-run
./skills update engineering --user
```

或者在 `bundles/engineering` 目录使用独立管理器：

```bash
python3 scripts/manage.py install --user
python3 scripts/manage.py update --user --dry-run
python3 scripts/manage.py update --user
python3 scripts/manage.py status --user
python3 scripts/manage.py uninstall --user --dry-run
python3 scripts/manage.py uninstall --user
```

项目级安装将 `--user` 换成 `--repo /absolute/path/to/project-root`；两个作用域独立，不要无意间安装同名副本。`update` 使用本地新版源码，不联网下载。未受管理的冲突不会被静默接管；明确要替换时才使用 `--replace`，它会先备份原件。

独立 collection 管理器不改 `config.toml`、`AGENTS.md`、模型、MCP 或权限。根目录 CLI 对用户级操作另有既存的 AGENTS.md 安装/备份逻辑，详见根目录 README。此次修改更新的是该规则模板，不改变安装器行为，也不会直接更新你的个人安装。

Skills 安装在 `$HOME/.agents/skills`；角色在 `$CODEX_HOME/agents`，未设置 CODEX_HOME 时为 `~/.codex/agents`。项目级对应 `.agents/skills` 与 `.codex/agents`。Skill 内的 `agents/openai.yaml` 是调用元数据，不是独立角色 TOML。

安装或更新后开启新任务，并按 [运行检查](docs/runtime-smoke-test.md) 核实真实加载和权限。部分安装如果缺少交付 Skill 或必要角色，必须报告缺失，不能在 Chat 偷偷安装或跳过验证。

## 按需安装与恢复

根目录 `./skills install` 提供交互选择，也支持：

```sh
./skills install --mode skill --skill investigate --agent repo_mapper --user
./skills update --mode skill --skill investigate --user
./skills uninstall --mode skill --agent repo_mapper --user
```

只安装选择的条目，不隐式安装提示的 companion。部分安装的 update 不自动扩展为整包；之后安装 engineering 整包会补齐缺项并保留已有受管理内容。

更新会先备份再替换受管理文件，包括本地模型定制。卸载也先备份当前内容，再恢复最初被替换的原件；原始备份缺失或改变时停止。不要删除仍需用于恢复的 `skillbundle-backups`。没有所有权记录时不会猜测删除其他文件。

删除源码目录后，已安装的管理器仍可用于 status/uninstall：

```bash
python3 ~/.codex/skillbundle/manage.py status --user
python3 ~/.codex/skillbundle/manage.py uninstall --user
```

使用自定义 CODEX_HOME 或项目级安装时改用相应路径。管理器可以回滚捕获到的失败，但不承诺断电或强杀下的跨目录原子性；不要与活跃工作流或其他写入并发更新。

v3.1 迁移会校验旧所有权、保留原始恢复点并移除旧路由支持文件。`create-deviceshifu` 自 v4.2 起是[独立 collection](../create-deviceshifu/README.md)；从 v4.1 更新后可用 `./skills install create-deviceshifu --user` 单独安装。更多细节见 [迁移与恢复](docs/migration.zh-CN.md)。

## 原生角色与模型

本次不改变角色、模型、推理强度或 sandbox 权限。角色 TOML 中固定的模型/effort 优先于 spawn 参数；需要更强能力时选择对应 `_deep`，不是对同一角色口头覆盖。基础与 deep 职责和权限一致，不能靠换模型获得缺失的产品决定或操作权限。

默认分工与来源见 [英文说明](README.md) 和 [官方来源](docs/sources.md)。模型可用性、实际加载和身份必须在运行时确认。`config/config.toml.example` 仅提供可选原生配置；已有 `[agents]` 时合并键，不要重复表头。

## 验证

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

[当前仓库验证记录](../../docs/validation.md) 与 [历史包报告](docs/VALIDATION.md) 分开。离线指令契约检查不证明真实 Codex 对话行为通过；两种入口、停止、恢复与取消执行等场景见 [行为评测](evals/cases.md)。未执行的验证必须明确标记，不能把历史 PASS 当作本次结果。
