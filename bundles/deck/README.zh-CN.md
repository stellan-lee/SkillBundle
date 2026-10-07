# Codex PPT Bundle · v1.2.0

**输入 One Pager、补充要求和可选旧 PPT／参考，使用 `$deck` 生成或修改 PPT。**
这是一套本地 Skills + 原生 Codex Subagents，不需要独立 Runtime 服务。流程、按需引用的规则、设计 Profile、组件、脚本和验收样例都放在 Skill 内。主 Agent 负责整稿，子代理只承担明确的专业任务。

## 1. 解压后先安装

需要 Python 3.11+。以下命令在解压出的 `codex-deck-bundle` 目录执行。

**个人使用：**
```bash
python3 scripts/manage.py install --user --dry-run
python3 scripts/manage.py install --user
```

**只给一个项目使用：**将路径替换为已存在的项目目录。
```bash
python3 scripts/manage.py install --project /path/to/project --dry-run
python3 scripts/manage.py install --project /path/to/project
```

不用两种都安装。个人安装位置：
```text
~/.agents/skills/deck/
~/.agents/skills/deck-review/
~/.codex/agents/deck_source_analyst.toml
~/.codex/agents/deck_experience_builder.toml
~/.codex/agents/deck_data_modeler.toml
~/.codex/agents/deck_visual_reviewer.toml
~/.codex/deck-bundle/state.json
```

项目安装使用项目下的 `.agents/skills/` 和 `.codex/agents/`。
个人安装会尊重 `CODEX_HOME`，也可显式传 `--codex-home /path/to/codex-home`；个人 Skills 仍在 `~/.agents/skills/`。

**安装器不会修改 `config.toml`、`AGENTS.md`，不会更改其他 agent/skill，不会自动下载依赖或使用你的账户。** 已有同名未托管目录或文件会报冲突，不会覆盖。既有同名工具可先人工重命名，或选择一个没有冲突的项目安装。

若安装后没有发现新入口，重新启动 Codex 会话；确认当前版本支持独立 `.codex/agents/*.toml`。项目配置可能受本地信任设置影响。API 与路径核对依据见 [SOURCES](docs/SOURCES.md)，本包不代替本机 Codex 的权限策略。

## 2. 直接怎么用

### 新建 PPT
```text
$deck

根据 ./inputs/onepager.md 生成一份客户主讲 PPT。
补充要求：产品体验优先，不要把 One Pager 逐段搬进幻灯片。
参考 ./inputs/old.pptx：只复用品牌和已确认案例，不继承旧版产品范围。
允许用明确标注的模拟数据做产品演示；财务内容只做关系示意，不编报价。
使用 product-first profile。输出 PPTX、PDF 和页面总览。
完成后先内部渲染、审阅和修正，再交付。
```

只提供 One Pager 也能启动；参考文件、页数、语言和财务页都不是必填。材料存在关键矛盾时会集中提问，不会悄悄替用户决定功能、客户身份或收益承诺。

### 复用本会话认可的表达风格
```text
$deck

根据 ./inputs/onepager.md 做 PPT，使用 css-approved profile。
借鉴其中的问题、结果、操作和依据联动，以及最后认可的截图呈现方式。
不要沿用 CSS 客户名、DMALL Logo、200 店、千元预算或冷藏数据。
未给出的产品能力不能直接说成已交付。
```

`css-approved` 是可选的本地私有参考，含四张已认可产品演示页；不是品牌模板，更不是通用事实源。默认 `product-first` 不会主动加载全部截图。

### 修改既有 PPT
```text
$deck

修改 ./inputs/proposal.pptx。
只调整右下角编号 3–6 的产品演示页，让结果、操作和依据更直观。
大封面不计入上述编号；其他页面、财务口径和已确认名称保持不变。
先定位实际幻灯片与对象，再修改、渲染，并比较未受影响的页面。
输出新文件，不覆盖原稿。
```

同一 Skill 自动选择局部修订或较大范围改稿，不会每次默认重建全稿。极小的改字任务不强制启动四个子代理或生成产品原型。

### 只审阅，不修改
```text
$deck-review

检查 ./inputs/proposal.pptx。
重点检查产品演示是否像文档、图表与文案是否一致、实际投屏是否可读。
只提出有页面依据的实质问题；不修改原文件，也不要重新定义已确认产品范围。
```

## 3. 谁负责什么

| 入口／角色 | 职责 |
|---|---|
| `$deck`／主 Agent | 需求约定、Story Line、整稿、任务分发、修复与交付 |
| `$deck-review` | 只读评审，可输出报告，不修改源 PPT |
| `deck_source_analyst` | 事实、目标、假设、案例与来源映射；只读 |
| `deck_experience_builder` | 有需要时制作产品状态、局部交互和可截图素材 |
| `deck_data_modeler` | 共享模拟数据、数值图表、现金模型与一致性测试 |
| `deck_visual_reviewer` | 查看最终渲染的独立审阅；只读，不继续委派 |

主 Agent 才能集成最终 PPT。子代理不按页各自写故事；有需要才调用，彼此使用独立输出范围。只读子代理返回报告，由主 Agent 保存，不能伪造“已获得独立审阅”。

v1.2.0 起，四个 Deck 子代理默认使用明确的 GPT-6.1 Sol 策略，而不是继承主线程模型：`deck_source_analyst` 使用 medium；`deck_experience_builder`、`deck_data_modeler`、`deck_visual_reviewer` 使用 high。安装器仍不会修改你的全局／主模型。需要按角色覆盖时：
```bash
# 编辑 models.example.json，仅填写账户和当前 Codex 版本实际支持的值
python3 scripts/manage.py update --user --model-policy ./models.example.json
```

模型策略保存在安装状态中，后续更新默认保留；自定义策略会合并到 bundle 默认值。提供空 JSON `{}` 会回到 bundle 的 GPT-6.1 Sol 默认值，而不是回到主线程继承。`config.example.toml` 是可选并发设置示例，需要手工合并，安装器不写入它。`AGENTS.example.md` 同样只供选择性合并。

## 4. Skill 内部结构

```text
skills/deck/
├── SKILL.md                 # 入口与按需读取索引
├── references/              # 流程、来源、UI、数据、修改、验收
├── profiles/                # 默认表达风格／本会话参考／反例
├── assets/reference/        # 4 张私有参考图＋来源记录
├── components/
│   ├── pptx/                # 原生文本、图表、图片占位的基础函数
│   └── ui/                  # 本地交互演示样例；不是原产品源码
├── scripts/                 # 检查、渲染、比较、现金模型等工具
├── schemas/                 # 制作约定、页面计划、审阅结构
├── templates/               # 任务记录模板
└── examples/                # One Pager、回归任务和测试数据
```

这些不是常驻 Runtime。Codex 按 Skill 指示引用相关文件，复制需要修改的组件到工作目录再使用；不应直接把安装目录当成项目输出目录。

新建任务一般保存在项目 `.deck/<job-id>/`，记录 `brief.json`、`slides.json`、数据、素材、渲染和审阅。用户不需要手写 JSON，模板由 Agent 整理和填写。

## 5. 首次运行环境

安装 bundle 只需要 Python 标准库。**实际 PPT 制作和渲染需要相应本地工具。**

```bash
python3 ~/.agents/skills/deck/scripts/doctor.py --json
```

参考依赖按需要安装到项目本地，而非全局；命令会下载外部包，先确认你允许这一步。
```bash
# 在用于制作 PPT 的项目中执行
python3 -m venv .venv
.venv/bin/python -m pip install -r "$HOME/.agents/skills/deck/requirements.txt"

# Node 工具也放到独立目录，不修改项目既有 package.json
mkdir -p .deck-tools
cp "$HOME/.agents/skills/deck/package.json" .deck-tools/package.json
(cd .deck-tools && npm install)

# 只有需要 UI 截图且本机无受支持 Chromium 时才下载浏览器
(cd .deck-tools && npx playwright install chromium)
export NODE_PATH="$PWD/.deck-tools/node_modules${NODE_PATH:+:$NODE_PATH}"
```

PPTX → PDF 渲染默认使用已安装的 LibreOffice；macOS 支持检测 `/Applications/LibreOffice.app/Contents/MacOS/soffice`。也可使用环境里已有的受支持渲染方式，但必须如实记录。这个包不会偷偷安装系统软件。

没有渲染器或无法查看图像时，产物可保存为草稿，但不能称为“已经完成视觉验收”。没有子代理能力时，需明确说明；只有用户允许时才降级自审，不能把主 Agent 自审写成独立审阅。

## 6. 安全更新与卸载

从新版本 ZIP 解压目录运行：
```bash
python3 scripts/manage.py status --user
python3 scripts/manage.py update --user --dry-run
python3 scripts/manage.py update --user

python3 scripts/manage.py uninstall --user --dry-run
python3 scripts/manage.py uninstall --user
```

项目作用域把 `--user` 换为同一个 `--project /path/to/project`。

若你手改过托管文件，更新／卸载默认拒绝丢弃修改。确认后可显式使用 `--backup-modified`；原字节先备份到安装状态目录中的 `backups/`。卸载只删除状态表中记录的文件，用户额外创建的文件和备份保留。**没有 `state.json` 时不猜测删除路径。**

更新是本地文件更新，不包含远程自动更新；保留解压包的管理脚本用于维护。失败会尝试回滚已应用的文件变更，日志说明结果。

## 7. 交付与限制

- 用户只提交一次需求，主要修正在内部完成；默认最多两轮定向修复，不保证每次都一次得到审美完全一致的成品。
- 默认交付 PPTX、PDF 和总览；根据任务再附原型／图表源码。文本和图表尽量原生可编辑，UI 截图通过源码重新生成，不宣称截图里的元素都能在 PowerPoint 单独编辑。
- `check_job.py` 检查结构、哈希、新旧渲染、审阅覆盖和现金模型的一致性；不能替代真人／模型看图，不能证明引用内容真实或审阅者真的执行了任务。
- 不会把“发布会式视觉效果”“同类最佳体验”当作固定结论。参考优先级、事实范围和验收标准先约定，评审不能无限换标准。
- 不会默认写死 15 页、冷链行业、DMALL 品牌、千元硬件、200 家店或 TCO／ROI 页面。
- 私有参考只留在本地 Skill；没有打包完整客户 PPT、字体文件、密钥、模型凭证、node_modules 或浏览器。

本次实际测试和没有测试的范围详见 [TEST_REPORT.md](TEST_REPORT.md)。本机首次使用的检查建议：用一个小 One Pager 跑通生成，再做一次只改标题的修订，确认 Codex 发现、权限与本机渲染均正常。

## 按需选择安装（v1.2.0）

在仓库根目录执行 `./skills install`，可以选择整个 deck 包，或只选择其中的
Skills、Subagents。支持跨包多选，也支持非交互命令：

```sh
./skills install --mode skill --skill deck-review --agent deck_visual_reviewer --user
./skills update --mode skill --skill deck-review --user
./skills uninstall --mode skill --agent deck_visual_reviewer --user
```

只安装显式选择的条目，不自动安装其他 Agent。后续安装整包会补齐缺少条目，
不会覆盖已有受管理内容；要刷新内容请用 update。部分安装的更新保持原选择，
单项卸载不会删除其他条目。本地修改仍受 `--backup-modified` 保护。
当前验证结果见 [仓库验证记录](../../docs/validation.md)。
