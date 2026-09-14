# 迁移、所有权与恢复

## v3.1 → v4

停止使用旧 bundle 的活跃任务，在新 v4 目录运行：

```bash
python3 scripts/manage.py update --user --dry-run
python3 scripts/manage.py update --user
```

项目安装用 `--repo /absolute/project/root` 替换 `--user`。迁移只操作这个目标，不自动扫描并卸载其他项目的同名安装。

迁移读取旧 `skillbundle-v3-state.json`，要求 schema=1、v3.1 版本、正确的 2 个 Skill、10 个基础角色与 support 路径，且路径匹配当前安装目标。未知、重复、跨目录指向、缺失的所有权条目会被拒绝。不会运行旧管理器，也不会把最新文件或相似名称当作所有权证明。

当前旧内容先保存到新的 `skillbundle-backups`。基础文件更新为 v4，自带方法引用；8 个加强配置按新文件安装。旧 support 和 v3 状态退役。若旧 support 在安装前就是其他原始内容，会恢复那份原件，而不是丢弃用户内容。

旧状态记录的原始恢复点被读取、检查并复制进 v4 备份。之后 v4 卸载恢复**安装任何 bundle 之前**的原件，而不是恢复一份处于安装状态的 v3.1。旧 v3 备份可另行归档；新 v4 所引用的备份必须保留。

## 旧状态缺失或损坏

v4 不从同名目录猜测安装状态。如果只有 v3 支持目录、没有可用的 v3.1 state，先用 v3.1 release 的管理器预览 legacy uninstall，人工核对目标和备份后处理旧安装，再安装 v4。不要直接删文件或伪造 state 来绕过检查。

已有 v4 state 与 v3 state 同时出现会停止，要求先确认哪个安装记录有效。损坏、跨目标或被篡改的原始恢复路径同样不会被跟随。

## 更新时的本地修改

对已登记文件，`update` 会备份并替换，包括手工修改的模型/effort、Skill 文本或额外放进本包 Skill 目录的文件。保留的备份可以提取这些定制。需要长期定制时，先在新 release 的角色 TOML 保留设置，再更新。

不在安装记录中的新角色同名冲突，需要 `--replace` 明确授权，原文件仍会成为卸载恢复点。其他 Skills、其他角色、config.toml、AGENTS.md 和 MCP 配置不会被更新。

## 卸载

```bash
python3 ~/.codex/skillbundle/manage.py uninstall --user --dry-run
python3 ~/.codex/skillbundle/manage.py uninstall --user
```

即使被管理的一个文件已被人工删除，仍会按记录恢复安装前原件。当前被修改内容在卸载前会备份。无 state 时报告 NOT_INSTALLED，不执行同名清理。

只删除本包登记的 manager、VERSION 与 state；管理目录里的其他个人文件会留下。空管理目录可删除，备份目录始终保留。脚本不会顺便清空 `.agents`、`.codex/agents` 或别的项目目录。

## 失败与恢复

每次实际变更先写备份及 `restore-map.json`，然后替换目标。清单记录每个变更前目标和保存路径；`saved: null` 表示原先不存在。完成时状态为 COMMITTED；可捕获异常回滚后为 ROLLED_BACK，回滚也失败则为 ROLLBACK_INCOMPLETE。

不要把一个 update 的备份当成最初原始文件：update 快照用于恢复到更新前，state 中的 origin 才用于最终卸载恢复。内部摘要用于检测篡改，不是工作流要求的人类审批编号。

管理器对异常、可捕获中断和 state 写入失败进行回滚，但不声称在强杀或突然断电时跨目录原子提交。如果进程被强杀，先保留当前文件和备份，确认没有其他安装器仍运行，再依据该次 `restore-map.json` 核对需要恢复的路径；不要盲目重跑旧卸载器或清理备份。备份清单应当与当前用户/项目目标一致，不能跟随不明来源的恢复路径。

`skillbundle.lock` 防止管理器同时运行。强杀可能留下锁；确认对应进程已停止并检查上次恢复清单后，才能人工移除这个锁。安装器不能锁住编辑器或 Codex 的写入，因此应在活跃工作流停止后管理安装。

本安装器保守拒绝受管理目标或其内部符号链接。Codex 支持某些链接形式，不代表本管理器会替你操作它们；先整理到明确的普通目录安装方案，不要通过 `--replace` 绕过链接边界。
