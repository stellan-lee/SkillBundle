# Create deviceShifu

一个独立的 Codex skill：把设备文档、点位表、已有驱动或明确需求，转成可交付的 deviceShifu。
它不选择模型，不依赖 Shifu Agent 的状态机，不安装集群，也不默认执行实机控制。

## 安装

推荐在需要制作 deviceShifu 的项目根目录运行：

```bash
mkdir -p .agents/skills
unzip -n ~/Downloads/create-deviceshifu.zip -d .agents/skills
```

压缩包内已经包含 `create-deviceshifu/` 目录；不要再嵌套一层同名目录。
`-n` 不覆盖已有文件。首次安装后应存在：

```text
.agents/skills/create-deviceshifu/SKILL.md
```

需要用户级安装时，将目标改成：

```bash
mkdir -p "$HOME/.agents/skills"
unzip -n ~/Downloads/create-deviceshifu.zip -d "$HOME/.agents/skills"
```

安装一次即可，不要同时在多个发现目录里放同名副本。
当前官方文档使用 `.agents/skills`；本包不要求修改 `config.toml` 或注册 subagent。
文件名/下载位置不同，替换上面的压缩包路径。新版本未出现在选择器时，重启 Codex。
配置了显式调用：使用 `$create-deviceshifu`，不会因为普通讨论而自动触发。

## 使用：从文档制作

```text
$create-deviceshifu

根据 docs/ 中的设备协议和点位表，在当前项目中制作 deviceShifu。
只实现需求中明确列出的能力，不要额外添加 restart 或 enable/disable。
对外通过 MQTT 发布，沿用项目已有的 schema，返回转换后的值和单位。
优先检查能否复用现有 Shifu runtime + 配置，再决定是否编写新程序。
这次只完成实现、部署文件和本地测试，不连接实机、不部署、不执行控制。
```

## 使用：把现有程序改成 deviceShifu

```text
$create-deviceshifu

将当前项目中已能工作的设备采集程序接入 Shifu。
保留现有协议通信和数据处理，补齐 EdgeDevice 绑定、官方 SDK、配置加载、
真实设备健康状态、接口描述、部署资源和测试。
保持已有 device_id 不变，不重写整套程序，不创建另一台设备记录。
本次先完成本地可验证的部分，实机与集群验证未执行就明确标记。
```

## 使用：需要控制能力

```text
$create-deviceshifu

在现有 deviceShifu 中增加需求明确列出的控制能力。
从设备文档确认写入含义、单位、范围、前置条件和反馈方式。
实现参数校验、权限边界、超时、重复命令处理和结果确认。
只在模拟设备上测试写入；没有我的具体操作授权，不向真实设备发控制命令。
```

## 它要求交付什么

| 范围 | 交付要求 |
|---|---|
| 设备接入 | 复用配置/运行时，或经过测试的设备通信实现 |
| Shifu 集成 | 稳定身份、EdgeDevice、配置、SDK/已有集成、设备状态 |
| 数据与控制 | 语义正确、单位转换、错误与陈旧数据处理；控制仅在请求范围内 |
| 对外接口 | HTTP capability + OpenAPI，或发布 schema + topic/传输契约 |
| 部署 | 一致的资源、权限、配置和构建/镜像信息；不强制多容器或 HTTP Service |
| 验收 | 实际测试证据；明确区分本地通过、集群通过、实机通过、未测试 |

主 `SKILL.md` 是短流程；`references/` 按需读取。`assets/` 提供交付记录模板。
没有额外 orchestrator、模型配置、运行时依赖或隐藏安装脚本。
SDK/CRD/API 的固定版本记录在 source notes；每次制作仍需核对实际目标版本。

## 边界

“使用 SDK”不自动证明健康状态真正写进了 Kubernetes；需要实 API 读回验证。
“MQTT 收到 ACK”不自动证明控制动作已完成；需要设备反馈。
“能启动容器”不自动证明实际设备、单位转换或生产环境已通过验证。
这些是验收要求，不是由 Markdown 自动执行的安全隔离；实际权限仍由 Codex、
运行环境、集群 RBAC、Broker ACL 和设备控制权限负责。

本包制作时已核对列出的上游源码与规范，但未在用户的 Codex 客户端、Kubernetes
集群或真实设备上执行。具体设备实现应由调用此 skill 的 Codex 会话完成并测试。

## 更新与卸载

先保存本地修改。更新时不要用 `unzip -n` 混合两个版本；将整个旧 skill 目录移动到
技能发现目录之外备份，再解压新版本。卸载只删除对应 `create-deviceshifu/` 目录，
不需要修改 Codex 配置，不删除任何生成的设备项目。

版本：1.2.0。来源和兼容性检查日期：2026-09-30。
更多来源见 [references/sources.md](references/sources.md)。


## 可选 Engineering Companions

`create-deviceshifu` 仍然是独立 Skill，不强依赖 engineering bundle，也不会自动安装 Agent。若同一作用域已经安装 `implementer`、`contract_analyst`、`code_reviewer`，复杂实现可把一个明确的写入切片交给 `implementer`，涉及 API/schema/service 边界时可让 `contract_analyst` 独立核对，最终稳定候选可由新的 `code_reviewer` 独立审阅。每个 worktree 默认只有一个 writer；没有这些 Agent 时继续单 Skill 执行，并明确未获得独立审阅，不伪造结果。
