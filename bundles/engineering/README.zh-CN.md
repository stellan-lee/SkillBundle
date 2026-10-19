# SkillBundle v4 — Native-first

**两个入口：正常开发直接交付，调查模式可选：**

```text
$deliver-pr 描述边界清楚的开发任务  # 自动执行至 Draft PR

# 可选：只读调查与方案
$investigate 描述问题或需求
```

2 个工作流 Skills；10 种专职 Subagents；8 个原生 `_deep` 加强配置。

`$investigate` 现在遇到执行顺序、跨服务调用或状态变化时，会优先展示依据当前代码绘制的**轻量 Mermaid Workflow**（默认 5–9 个业务步骤，必要时最多 12 个），再提供关键代码证据；纯配置问题不强行画图。仅调查现有行为时不再强制提出开发方案，仍保持只读。规则见 [workflow.md](skills/investigate/references/workflow.md)。加强配置与原职责完全相同，只改变模型和推理强度，**不是额外八个阶段，也不是每次启动十八个 Agent**。

指令和配置使用英文。适用于当前官方文档描述的**本地 Codex App / CLI / IDE**，不是 ChatGPT 网页通用插件。配置依据见 [官方来源](docs/sources.md)；未承诺一个未经实测的最低客户端版本。

v4.2.0 将 `create-deviceshifu` 移至[独立安装包](../create-deviceshifu/README.md)。
从 v4.1.0 更新时，会备份并移除旧包管理的副本；如有安装前原件，则恢复原件。
随后从仓库根目录运行 `./skills install create-deviceshifu --user` 单独安装。
如果恢复了原件，请先将它移到其他位置，独立安装器不会覆盖未受其管理的目录。

## 交互式与按需安装（v4.4.0）

在仓库根目录运行 `./skills install`，选择整包模式或 Skill 模式。
Skill 模式可跨包勾选一个或多个 Skills、Subagents，只安装所选项。
也可直接运行：

```sh
./skills install --mode skill --skill investigate --agent repo_mapper --user
./skills update --mode skill --skill investigate --user
./skills uninstall --mode skill --agent repo_mapper --user
```

安装其他条目不会改动已有受管理内容；之后安装 engineering 整包会补齐缺少的条目。
对部分安装执行 update 只更新已安装的选择，不自动补齐整包。
预览会提示工作流引用但未选择的 Agent，不会偷偷安装。旧安装默认保持整包语义。

## 相比 v3.1 的变化

移除了运行时必需的 `routing.toml`、`route.py`、支持目录绑定和外部 WORKER-CONTRACT 文件。现在两个 Skills 自带全部方法引用，角色 TOML 自带模型、推理强度与稳定职责。

**纠正此前的一点：角色 TOML 中的 `model` 和 `model_reasoning_effort` 优先于 spawn 参数。** 因此，不使用“固定 Terra 的同一个角色，在 spawn 时覆盖为 Astra”的方案；需要更强能力时，主 Agent 选择对应的 `_deep` 原生角色。整个过程不需要你手动指定角色或模型。

安装不会修改 `config.toml`、`AGENTS.md`、主模型、MCP、权限或其他无关 Skills/Agents。安装管理脚本只在安装、更新、检查、卸载时运行，**执行工作流不需要 Python**。脚本需要 Python 3.11+，只有标准库依赖。

## 已安装 v3.1：更新到 v4

先停止正在使用旧 bundle 的任务；解压 v4，在**新包目录**执行：

```bash
cd SkillBundle-v4
python3 scripts/manage.py update --user --dry-run
python3 scripts/manage.py update --user
```

更新会读取并校验 v3.1 的安装记录，备份当前受管理内容，安装原生角色与 Skills，移除已迁出的旧路由支持文件和 v3 状态文件，并保留安装前原始文件的恢复点。不会执行旧脚本。

对于已有项目级安装，使用以下命令**替代**全局命令：

```bash
python3 scripts/manage.py update --repo /absolute/path/to/project-root
```

用户级与项目级是两个独立安装目标；更新其中一个不会偷偷修改另一个。

`update` 不联网下载版本。下载新版 → 解压 → 从新版目录执行 `update`。如果新增角色与不属于旧安装的同名文件冲突，先查看预览；确认替换后加 `--replace`，会先保留原文件。

## 首次安装

```bash
cd SkillBundle-v4
python3 scripts/manage.py install --user
```

遇到同名不同内容时会停止，不会直接覆盖。确认要接管这些准确路径后：

```bash
python3 scripts/manage.py install --user --replace
```

项目安装把 `--user` 换成 `--repo /absolute/path/to/project-root`。没有安装记录时 `update` 会报错，不会将不明文件推定为本包所有。

## 查看与卸载

```bash
python3 scripts/manage.py status --user
python3 scripts/manage.py uninstall --user --dry-run
python3 scripts/manage.py uninstall --user
```

`status` 显示文件是否存在/被修改，以及 TOML 中**配置的**模型；不代表实际子线程已使用该模型。

即使删除了解压目录，全局安装后仍可运行：

```bash
python3 ~/.codex/skillbundle/manage.py status --user
python3 ~/.codex/skillbundle/manage.py uninstall --user
```

设置了 `CODEX_HOME` 时，用相应路径替换 `~/.codex`。项目级可从项目下 `.codex/skillbundle/manage.py` 执行，并提供 `--repo`。

卸载处理安装记录中经路径校验的本包内容，备份当前版本，并恢复最初被替换的原文件。**安装后自己修改过的受管理文件也会先备份，不会直接丢弃。** 原始备份丢失或被修改时，停止而不是假装恢复成功。没有记录时不会猜测并删除同名 Skills 或 Agents。

更新会替换受管理文件，包括本地自定义模型配置，并保留更新前副本；要持续保留定制模型，可在新 release 的 TOML 中保留你的设置后更新。不要在活跃任务中改角色配置。

## 安装后的结构

```text
~/.agents/skills/
├── investigate/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/              自带全部方法，不跨目录引用支持文件
└── deliver-pr/
    ├── SKILL.md
    ├── agents/openai.yaml
    └── references/

~/.codex/
├── agents/
│   ├── repo_mapper.toml
│   ├── docs_checker.toml
│   ├── ...                     其余基础角色
│   └── *_deep.toml             对应职责的加强配置
├── skillbundle/
│   ├── manage.py               仅安装管理使用，不是运行时框架
│   ├── VERSION
│   └── state.json              安装所有权和恢复点，不是任务状态数据库
└── skillbundle-backups/         更新/卸载前的内容与恢复清单
```

项目级安装使用项目内 `.agents/skills` 和 `.codex`。设置 `CODEX_HOME` 只改变本安装器的用户级 Codex 路径，Skills 仍在 `$HOME/.agents/skills`。

**不需要在 `config.toml` 逐个注册这些角色或引用一个 bundle folder。** `skills/*/agents/openai.yaml` 是 Skill 的展示/调用元数据，不是 custom subagent 配置。原生 subagent 是 `.codex/agents/*.toml`。

## 原生模型配置

| 基础角色 | 职责 | 本包初始模型 / effort | 加强版 |
| --- | --- | --- | --- |
| `repo_mapper` | 定位入口、实现、测试 | Luna / low | 无 |
| `docs_checker` | 确认一个外部版本事实 | Luna / low | 无 |
| `flow_tracer` | 追踪一条执行/数据/状态路径 | Sol / medium | `_deep` |
| `contract_analyst` | 对照边界两端 contract | Sol / medium | `_deep` |
| `behavior_verifier` | 真实复现与行为验证 | Luna / medium | `_deep` |
| `designer` | 分析一个必要设计取舍 | Sol / medium | `_deep` |
| `scope_guard` | 独立检查方案的遗漏、冲突、越界 | Luna / medium | `_deep` |
| `implementer` | 实现一个批准的切片与单测 | Sol / medium | `_deep` |
| `test_author` | 独立回归、contract、E2E 测试 | Sol / medium | `_deep` |
| `code_reviewer` | 独立审查完整候选 | Sol / medium | `_deep` |

全部 `_deep` 初始使用 Astra / high。这些分配是本包的初始工程策略，不是经实测得出的最优模型组合，也不保证更快或更省 token。

例如：

```toml
# ~/.codex/agents/contract_analyst.toml
model = "gpt-6-sol"
model_reasoning_effort = "medium"
```

```toml
# ~/.codex/agents/contract_analyst_deep.toml
model = "gpt-6-astra"
model_reasoning_effort = "high"
```

改模型只改相应角色 TOML，不改工作流 Skills。权限不足、需求缺失和未批准的决定不靠换模型解决。当前客户端或账号拒绝某个模型时，必须报告，不能谎称角色成功运行。

## 可选设置，不是安装必需项

`config/config.toml.example` 仅展示原生子线程开关和并发上限。已有 `[agents]` 时合并键，不要重复追加表头。安装器不自动写入。若现有配置禁用了 subagent，它会尽可能提示，但不会自行提升权限。

`config/AGENTS.md.snippet` 只是可手工合并的短说明；**不需要加入 AGENTS.md 才能使用这两个 Skills**。工作流本身已包含编排规则，避免重复配置同一份流程。

安装/更新后新开一个 Codex 任务；按 [运行检查](docs/runtime-smoke-test.md) 核实实际角色、模型及工具权限。用户级/项目级同时存在同名 Skill 时可能重复出现，应该只保留所需作用域的安装，不要让卸载脚本猜测另一份归属。

## 边界与恢复

`$investigate` 始终只读。明确调用 `$deliver-pr` 即授权当前边界清楚的任务，在既有仓库与工具权限内调查、最小设计、实现、测试、独立 Review 并创建 Draft PR；不再为正常方案或提交 PR 额外索取批准。新增产品行为、业务风险取舍、跨仓库授权及高风险/生产操作仍须明确升级确认。

默认同一 worktree 一个写入者；验证与 review 检查稳定候选。模型加强不放宽权限。reviewer 不成为修复者，旧候选的 PASS 不用于新候选。不能伪造真实复现、测试结果、独立审查或实际模型身份。

只创建/更新 Draft PR，不 merge、deploy、release、force-push、rebase、amend、reset 或 clean。跨仓库只读调查不意味着授权修改第二个仓库。

备份保留在 `skillbundle-backups`；不会自动清空。跨版本保留的最初原件也可能位于该目录，**不要在需要恢复时删除它**。管理脚本对可捕获错误进行回滚，备份清单先于变更写入；不声称对突然断电/强杀具备跨目录原子性。详见 [迁移与恢复](docs/migration.zh-CN.md)。

## 离线自检

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

结果见 [VALIDATION.md](docs/VALIDATION.md)。离线检查不证明 Codex App 已加载角色、账号模型权限可用，或行为评测已通过。实际工作流试验见 [evals/cases.md](evals/cases.md)。


## v4.4 模型分工

普通工程角色不再统一停留在 GPT-6 Sol：`flow_tracer`、`contract_analyst`、`implementer`、`test_author` 使用 GPT-6.1 Sol / medium；`designer`、`code_reviewer` 使用 GPT-6.1 Sol / high；`scope_guard` 使用 GPT-6.1 Sol / medium。`repo_mapper`、`docs_checker` 继续使用 Luna / low，`behavior_verifier` 继续使用 Luna / medium。所有 `_deep` 角色仍保持 Astra / high，只用于困难或高风险任务，不与普通角色重复执行。
