# see-balance

查看 DeepSeek / Codex / Claude Code / Grok (xAI) / Gemini (Antigravity) / Mistral Vibe 的余额和用量。

## 安装

```bash
bash install.sh
```

安装做了三件事：
1. 复制 `provider_balance.py` 到 `~/bin/`
2. 创建配置文件 `~/.see-balance.env`（如果不存在）
3. 提示你添加 shell alias

## 配置

编辑 `~/.see-balance.env`：

```bash
# 可选：手动指定 XAI_API_KEY
# XAI_API_KEY=xai-your-key-here
# 可选：有事在等你时发 Slack（见「Slack 提醒」）
# SLACK_WEBHOOK_URL=https://hooks.slack.com/...
# SEE_BALANCE_SLACK_DELAY=60
# 可选：另一台机器的 Codex 额度（见「远程 Codex」）。token 留在那台机器上。
# SEE_BALANCE_CODEX_REMOTE=jason@100.107.243.106
# 可选：固定 Antigravity 额度对应的 Google 账号
# SEE_BALANCE_GEMINI_ACCOUNT=you@example.com
# 可选：已开通的 Mistral 组织额度（也可写在 ~/Dev/.env；没写时用 Vibe 钥匙串里的密钥）
# MISTRAL_API_KEY=your-key-here

# 如需代理（VPN 场景）：
# HTTPS_PROXY=http://127.0.0.1:7890
```

- **DeepSeek key**：在 `~/Dev/.env` 里设置 `DEEP_SEEK_API_KEY`。进程环境变量优先，`~/.see-balance.env` 是备用配置。这三个位置也都支持 `DEEPSEEK_API_KEY`。密钥可在 [DeepSeek 开放平台](https://platform.deepseek.com/api_keys) 创建。
- **Codex**：自动读取 `~/.codex/auth.json`（运行 `codex login` 生成）。另一台机器的额度见「远程 Codex」。
- **Claude Code**：自动读取 macOS Keychain（`claude /login` 登录后自动写入）；Keychain 条目缺失或为空时回退到 `~/.claude/.credentials.json`（遵循 `CLAUDE_CONFIG_DIR`）
- **Grok (xAI)**：自动读取 `~/.grok/auth.json`（运行 `grok` / `grok login` 生成）或 `XAI_API_KEY`，直连 `cli-chat-proxy.grok.com` 查询：
  - **主周池**（Chat · Imagine · Voice · Build）：7d 使用百分比、进度与重置倒计时；
  - **Grok Bot 池**（Bot / Cursor 独立周额度）：独立周额度不占用主池；支持在 `~/.see-balance.env` 配置 `CURSOR_SESSION_TOKEN` 同步实测用量。
- **Gemini (Antigravity)**：运行 `agy` 登录 Google 账户。读取 [Antigravity CLI 状态栏](https://antigravity.google/docs/cli/statusline) 提供的 Gemini 5h / 7d 额度。`SEE_BALANCE_GEMINI_ACCOUNT` 用来校验登录邮箱。
- **Mistral**：按进程环境、`~/.see-balance.env`、`~/Dev/.env` 的顺序读取 `MISTRAL_API_KEY`。这三处都没有时，读取 Vibe 写在 macOS 钥匙串里的同一把密钥（服务 `ai.mistral.vibe`，账户 `MISTRAL_API_KEY`）。凭据需有组织用量读取权限。通过 [Mistral Billing API](https://docs.mistral.ai/api/endpoint/beta/billing) 显示 API 和 Vibe Code 各自的月额度，并纳入半小时采样。

## 远程 Codex

看另一台已经登录 Codex 的机器的额度，显示在本机 Codex 旁边（完整视图是 `🟢 Codex @label`，紧凑视图是 `CX@label`）。没设下面这个变量时不连接，输出和以前一样。

环境变量或 `~/.see-balance.env`，格式是 `[label=]user@host`，多台用逗号分隔。label 省略时用 host：

```bash
SEE_BALANCE_CODEX_REMOTE=jason@100.107.243.106
SEE_BALANCE_CODEX_REMOTE=box=jason@100.107.243.106,other=user@host
```

值不能以 `-` 开头，也不能含空格或 shell 元字符；不合法的那一段显示 ⚠，其余照常查。

查询在远程机器上执行：本机通过 `ssh` 把一段 Python 送到远程的 `python3 -`，由远程读取它自己的 `~/.codex/auth.json`，再请求 `https://chatgpt.com/backend-api/wham/usage`。access token 不会拷到这台机器，也不会出现在输出里；本机只解析用量 JSON。连不上、超时、401、远程没有 Codex 登录时，该行显示 ⚠，不影响其余 provider。`--watch` 里大约 60 秒内的再次刷新会沿用上一次的远程结果。

## 使用

```bash
# 推荐：加 alias 到 ~/.zshrc
alias see="python3 ~/bin/provider_balance.py --watch 15"

see                  # 每 15 分钟刷新
python3 ~/bin/provider_balance.py          # 一次性查询
python3 ~/bin/provider_balance.py --watch 30   # 每 30 分钟
python3 ~/bin/provider_balance.py --compact    # 每 provider 一行
python3 ~/bin/provider_balance.py --json       # 原始 JSON
python3 ~/bin/provider_balance.py --no-pet     # 不显示 Claude 宠物（或设 SEE_BALANCE_PET=0）
python3 ~/bin/provider_balance.py --pet-demo   # 不查接口，演示宠物的每种情绪
python3 ~/bin/provider_balance.py --sessions   # 只画一帧「会话」页，不查余额
python3 ~/bin/provider_balance.py --update     # 马上检查并安装上游最新版
python3 ~/bin/provider_balance.py --version    # 看当前版本
python3 ~/bin/provider_balance.py --slack-test # 发一条测试消息到 Slack，确认 webhook 可用
python3 ~/bin/provider_balance.py --no-update  # 这次不检查更新（或设 SEE_BALANCE_UPDATE=0）
python3 ~/bin/provider_balance.py --install-hooks    # 开启会话提醒（见下）
python3 ~/bin/provider_balance.py --uninstall-hooks  # 关掉会话提醒
```

`--watch` 在终端里运行时支持快捷键：**`p`** 显示/隐藏宠物，**`s`** 切换宠物（猫 / 兔子 / 小熊），**`t`** 在「用量」和「会话」两页之间切换，**`r`** 立即刷新，**`q`** 退出；有新版本时还有 **`u`** / **`k`** / **`n`**（见下）。

## 每半小时用量统计

macOS 上运行一次 `see --usage-install`，即可让 launchd 在每小时的整点和半点查询额度，无需保持 `see` 窗口打开。没有配置 `see` alias 时，可以用 `python3 ~/bin/provider_balance.py --usage-install`。

- 快照存到 `~/.see-balance/usage/samples.sqlite3`，每天首次运行时将昨天的 Markdown 表格写到同目录的 `YYYY-MM-DD.md`。
- `see --usage-report` 显示最近五个本地小时（含当前小时）的剩余额度百分比，每格取该小时最近一次成功采样。使用 `see --usage-report yesterday` 或 `see --usage-report 2026-11-26` 查看昨天或指定日期的用量增量。
- 按电脑本地时间划分半小时。Codex（含已配置的远程账号）、Claude 和 Grok 显示各个额度窗口增加的百分点。DeepSeek 显示人民币余额净下降。额度重置、接口失败、休眠或离线造成的缺测会在表格中标出。

开始采样前没有固定间隔的记录，首日报表可能不完整。每天 `23:30–24:00` 的用量需要次日零点的读数。

可在 `~/.see-balance/usage/sources.json` 里添加远程 Claude 和 Codex 来源。每个来源单独成列，`label` 应保持唯一。主机需能用 SSH 公钥无交互登录，且主机密钥已受信任。Docker 容器需要有 `python3`，以及可由指定容器用户读取的 Claude 登录凭据。

```json
[
  {"label": "Mini Codex", "host": "mac-mini", "provider": "codex"},
  {"label": "容器 Claude", "host": "other-mini", "provider": "claude", "container": "dev-account", "user": "dev", "docker": "/usr/local/bin/docker"}
]
```

每次采样都会重新读取这份配置。远端使用自己的凭据查额度，SSH 只返回用量和额度重置时间。后台采样失败的来源会留空，诊断见 `~/.see-balance/usage/launchd-error.log`。

## 会话提醒

Claude Code / Grok CLI 的会话在等你做决定时，宠物会挥手提醒你，底部列出是哪个项目的哪个会话、等了多久、要你决定什么：

```
👉 see-balance「待确认项手机推送」的 Claude 在等你选择（0h01m 前）
     ❓ 这次要部署到哪个环境？
        1 Staging   2 Production
        按数字选择 · Tab 换下一个会话 · 有别的想法就回 see-balance「待确认项手机推送」 那个会话里自己写，那边的选项还在
🔔 Agent24「CI 修复」的 Claude 在等你确认（0h03m 前）
     Bash：git push origin feat/x
     （按 Tab 切过来，就能在这里决定）
🔔 Brood 的 Claude 在等你批准计划（0h05m 前）
     📋 计划：重构 hook 安装流程
🔔 WeKnora 的 Grok 在等你回复（0h12m 前）：要不要我推送到 fork？
```

- **决策内容**：Claude Code 弹出决策框（权限确认、AskUserQuestion 选择题、批准计划）时，会列出具体的问题和选项、要跑的命令或要动的文件、计划标题。宠物气泡里依次轮播每个在等你的会话（每 4 秒换一个，标着 `2/3`）。
- **是哪个会话**：项目名后面跟着会话标题（`/rename` 起的名字，没有就用 Claude Code 自动起的、终端标签页上显示的那个），同一个项目开了好几个会话也分得清。
- **在宠物上直接决定**（`--watch` 开着时）：
  - 选中的那一框（👉）列出按键：选择题按数字选，多选题按数字勾选、选好按回车，有几道题就依次答完；权限确认按 `1` 允许、`2` 拒绝。`Tab` 换下一个会话。气泡固定显示 👉 选中的那个，数字键按的就是它；交完一个决定后 1.5 秒内的按键不算，连按不会落到下一个会话上。
  - 宠物上看不全的不让在宠物上决定：计划（只显示标题）、超过 1000 字的命令、太长的问题或选项。它们只显示，并提示回那个会话里看完再决定。
  - 决定会交回那个会话，它照你的选择接着干（拒绝时会话收到“用户在 see-balance 宠物上拒绝了这一步”，会换别的做法）。
  - 不支持打字：有别的想法就回那个会话里自己写，终端里的选项一直都在，哪边先答算哪边。
  - 原理：宠物开着时每秒摸一下 `~/.see-balance/pet.alive`；决策框弹出时 hook 看到宠物开着，就等宠物上的决定（写到 `~/.see-balance/decisions/`）。你先在终端答了、宠物关了超过 30 秒、或者等满 590 秒，hook 都会不输出地退出，照常走终端的对话框。宠物没开时 hook 不等，和以前一样。
  - 只管 Claude Code 的决策框；Grok 会话、“最后一句在问你”这类提醒还是回终端处理。

- **算“等你”的**：弹出权限确认 / MCP 表单（子 agent 弹的也算）；或者最后一句话在问你（以 `?` / `？` 结尾，正文中间的问号不算），之后一直没动静。干完活单纯空闲的不算。
- **自动消失**：你回了话、这一轮结束（包括出错结束、在 Grok 里拒绝权限）、会话关了，或者会话在提醒之后又有了新进展（你已经在终端里处理了）。超过 12 小时的提醒也不再显示。上一轮迟到的结束事件不会清掉这一轮的提醒；子 agent 这一轮结束只清它自己弹的提醒。
- **开启**：运行一次 `--install-hooks`。它会写一个只记录的 hook（`~/.see-balance/hook.py`），挂到 `~/.claude/settings.json` 的 `Notification` / `PermissionRequest` / `UserPromptSubmit` / `Stop` / `StopFailure` / `SessionEnd` 上。之前开过提醒的，升级后第一次运行会自动换上新的 hook 脚本、补挂新加的事件（别的 hook 不动）。Grok CLI 默认也读这个文件，所以两边都能覆盖；另外在 `~/.grok/hooks/see-balance.json` 挂一个只有 Grok 认识的 `StopCancelled`（在 Grok 里拒绝权限时用来清掉提醒）。新开的会话开始生效。`--uninstall-hooks` 只摘掉它自己装的那几条（看不懂的结构、你自己的 hook、原本就空的事件都不动）。
  - 改文件前备份为 `*.see-balance.bak`；已有的 hook 不动；`settings.json` 是符号链接（dotfiles）时改的是链接目标，权限不变。
  - hook 命令永远以 0 退出：哪怕 `hook.py` 被删了，也不会拦下你的输入或打断会话。只有 `PermissionRequest` 留着输出，用来交回你在宠物上做的决定（超时 600 秒）；其他事件什么都不输出。
- hook 只往 `~/.see-balance/attention.jsonl` 追加一行：会话 id、目录、事件类型和一小段说明（权限提示文字或最后那句问话）。决策框另记要你决定的内容：问题和选项、命令 / 文件路径 / 网址，或计划的第一行，每项截到 200 字以内；不记工具输出，也不记计划全文。日志文件只有你能读（0600）。显示前会去掉其中的控制字符，会话里的文字改不了你的终端。
- 宠物上的优先级：会话提醒 > 升级选项 > 用量情绪 > 工作中的会话 > 日常小动作。
- 日志超过 1MB 时轮换，只保留 12 小时内的记录，还在等的提醒不会丢。
- Codex 暂时没有可靠的“在等你”信号，还不支持。

## 外部提醒

别的本机程序也可以让宠物叫你，或者只在底部留一块状态。往 `~/.see-balance/notices/` 放一个 JSON 文件就是一条；删掉文件，这条就没了。不建这个目录的话，跟以前完全一样。

- `level` 为 `alert`：跟会话在等你一样，宠物会叫你。气泡第一行是 `title`（好几条在等时带 `2/3`），第二行是 `text`。底下是 `🔔 标题：那句话（多久前）`。和会话提醒放在一起轮播，会话在前（等得最久的排最前），然后才是这些文件（按文件名）。
- `level` 为 `status`：只在底部多一块，不改宠物的情绪。用量页和会话页都显示，最多 3 条，每条最多 4 行：

```
📋 构建
   main 通过
   还在跑 nightly
```

`ts` 是这件事开始的时间（Unix 秒），用来算「多久前」；没写、或不是数字，这条就不显示。`expires` 可以不写；写了的话，过了这个时间就不再显示，写成别的类型也不显示。文件超过 12 小时没改过的也不显示。别的 `level`、读不了、不是一个 JSON 对象、或超过 16KB 的文件都直接丢掉。显示前会去掉控制字符，并按终端宽度截断。

写的时候先落到临时文件再改名，免得读到半截：

```bash
mkdir -p ~/.see-balance/notices
cat > ~/.see-balance/notices/pr.json.tmp << 'EOF' && mv ~/.see-balance/notices/pr.json.tmp ~/.see-balance/notices/pr.json
{"level":"alert","title":"PR 要看","text":"有一个 PR 等你审","ts":1710000000,"action":"wake"}
EOF
```

状态条把 `"level"` 写成 `"status"`，正文放 `lines`（字符串数组）。`--watch` 不在交互终端里时，以及一次性查询，也会把 alert 那几行和这块状态印出来。

要绑按键，在 `~/.see-balance/actions.json` 里登记。提醒文件只写动作的名字（上面的 `"action":"wake"`），宠物只跑这里登记过的命令，绝不跑提醒文件里写的任何东西：

```json
{"wake": {"label": "重跑部署", "key": "w", "cmd": ["/absolute/path/wake", "pr"], "timeout": 60}}
```

这条 alert 正在显示时，按 `w` 就会在后台跑 `cmd`（不经过 shell）。`Tab` 切到它再按回车也一样。选中、而且这个动作可用时，底下多一行 `按 Enter / w 重跑部署`。跑着的时候再按不会重复开，宠物照常动；结束以后马上再读一遍提醒。没写 `timeout` 就按 60 秒停掉。

`key` 只能是一个小写字母，而且不能占已有的快捷键（`q` `u` `k` `n` `r` `t` `p` `s`，以及数字、Tab、回车）。占了的话动作还在，只是只能按回车触发。两个动作写了同一个键时，文件里靠后的那个同样只能按回车。

这几条是为了不让别的用户、或一条提醒本身，借宠物的手跑命令：提醒文件必须是你自己的（符号链接不算）；`actions.json` 必须是你自己的，而且群组和其他人不能写；`cmd` 必须是非空的字符串列表，第一个是本机上存在、并且你能执行的绝对路径。对不上的动作整条忽略。

## Slack 提醒

`--watch` 发现有事在等你决定（会话提醒，或 `level` 为 `alert` 的外部提醒），并且这件事已经连续等了至少 60 秒还没变，就用 Slack 的 Incoming Webhook 发一条。你可能几秒内就在终端里处理了，所以不满 60 秒不发。一次性查询不发。

建一个 Slack app，打开 Incoming Webhooks，选一个频道（例如只有你自己在的私有频道），把拿到的 URL 写进 `~/.see-balance.env`：

```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
```

URL 必须以 `https://hooks.slack.com/` 开头，不然当成没配。想先确认能发出去：`python3 provider_balance.py --slack-test`。

等多久可以改，单位是秒：

```bash
SEE_BALANCE_SLACK_DELAY=60
```

没写、或写的不是 ≥ 0 的整数，就还是 60 秒。这两项只在启动时读，改完要重启 `--watch`。

每条只发一次。发过的在 `~/.see-balance/slack-sent/` 里留一个文件（写上 `sent` 才算发过），所以同时开好几个 `--watch` 也不会发重。发送失败，或者 `--watch` 发到一半退出，就过 5 分钟再试，哪个 `--watch` 先到就由它发。

消息里只有：这台机器的短主机名、哪个项目的哪个会话在等、等你的是哪一类（选择、确认、批准计划、回复这些）、已经等了多久。工具名只有在不是「选择 / 批准计划」时才带上（这两类名字里已经写了）。外部提醒只带标题，没有标题就写「外部提醒」。

不会带上：问题原文、选项、命令、文件路径、计划标题、会话里最后那句问话，以及外部提醒的正文。

```
🔔 [my-mac] see-balance「待确认项手机推送」的 Claude 在等你选择（已等 0h01m）
🔔 [my-mac] see-balance「CI 修复」的 Claude 在等你确认（Bash）（已等 0h03m）
🔔 [my-mac] PR 要看（已等 0h02m）
```

## 会话视图

`--watch` 里按 **`t`** 在「用量」（默认）和「会话」之间切换。会话页是一张进程表，进行中的会话和它派出的子 agent 排成树，谁在干活、谁在等你，一眼能看完。长时间 Bash（后台循环、`grok` / `codex` 这类外部 agent、`gh` 轮询）不写 transcript 时，靠注册表和进程树留在表上：

```
会话 · Agent24 · 3 个会话（1 等你 · 1 运行）· 3 个子 agent       [用量] ‹会话› · t 切换 · q 退出

  状态     会话 / agent                                  在做什么                         时长
  ◆ 等你   Agent24「CI 修复」                            确认 Bash: git push origin feat/x   3m
  ● 运行   Agent24-wt-02b「知识组件集成」                跑着 2 条命令                     14s
  ├ ● 运行 codex-review「双审」                          Bash: codex exec …                6m
  │ ├ ○ 思考 general-purpose「核实发现 #2」              —                                12s
  │ └ ⚙ 外部 外部 Codex                                  codex exec …                      6m
  ├ ✓ 完成 grok-review「双审」                                                         1m 前
  └ ⚙ 命令 等 PR checks                                  gh pr checks --watch             14s
  ○ 空闲   Agent24「HANDOFF 文档」                       —                                 18m
```

- **算进行中的**：Claude Code 先看 `~/.claude/sessions/<pid>.json`（基目录和 `~/.claude/projects/` 一样遵循 `CLAUDE_CONFIG_DIR`；旁边的 `<pid>.<hash>.key` 忽略）。pid 还在，并且 `procStart`（UTC）跟 `ps` 已运行时间反推的启动时间对得上（差几秒也算；对不了就只看 pid 还在不在），这个会话就还在，不管 transcript 多久没写。对不上（pid 已被复用）或没进注册表的旧会话，仍用原来的规则：记录 15 分钟内有写入，或者正在等你（见「会话提醒」）；日志里已经 `SessionEnd` 的不算。Grok 看 `~/.grok/active_sessions.json`，进程还在才显示，名字写成「项目 的 Grok」（和底部提醒一样；Claude 的会话名不变）。注册表目录不存在或读不了时，Claude 的判定和以前完全一样。
- **正在跑的命令**：每次扫描只调一次 `ps -axww -o pid=,ppid=,etime=,command=`（大约 2 秒超时，失败就跳过这一截）。Claude 的 Bash 工具是 claude 进程直接的 zsh/bash 子进程，命令行带 `shell-snapshots` 的 `source` 和 `eval`；取出 `eval` 里的命令（`'"'"'` 和 `'\''` 都还原成单引号；`\012` 这类八进制还原成字符，换行当空白），在树里加一行 `⚙ 命令`，时长用这条 shell 已经跑了多久。名字看会话自己和进行中的子 agent 的末尾窗口（最近的优先，最多 20 条）：有一条 Bash 和这条命令对得上（空白收成一格后做前缀匹配）、而且带 description 时，用那段说明（收成一行）；否则名字是「后台命令」。末尾窗口对不上时，从记录末尾按块往前找发出这条命令的 Bash 说明（先是修改时间不早于启动的子 agent 记录，含已经做完的，再是会话自己；Grok 不找；`--watch` 每轮最多 2 秒、所有 shell 合计最多再读 32MB，下次接着翻，`--sessions` 一次最多 1GB），找到就用作名字，出错仍是「后台命令」。「在做什么」仍是命令本身。命令本身或它的任一子孙进程是 `grok` / `codex` 时，这一行改成 `⚙ 外部`，名字是「外部 Grok」/「外部 Codex」，找到 description 时写成「外部 Grok · 那段说明」，并带上命令。某个还在进行的子 agent，末尾窗口里的 Bash（最近的优先，最多 20 条）有一条和这条命令对得上（空白收成一格后做前缀匹配）时，挂在那个子 agent 下面，否则挂在会话下面。Grok 会话同样尽量把该 pid 下面这类 shell 挂成 `⚙` 行。不列 snapshot 包装、MCP server，以及不是这种 shell 的常驻进程。`⚙` 行既不算子 agent，也不算会话；会话下面有这种行时，表头里的「N 运行」和排序都把它算作运行。
- **子 agent**：挂在派出它的会话下面，树前缀是 `├` / `└` / `│`；它自己再派出的，再缩进一层。记录 10 分钟没更新就收起来；做完的再留 2 分钟，状态是 `✓ 完成`，时长写成 `1m 前`。
- **状态**：注册表的 `status` 决定会话自己这一行：`busy` 和 `shell` 是 `● 运行`（`shell` 的「在做什么」写成 `跑着 N 条命令`（N 是这个会话的 ⚙ 行数，含挂在子 agent 下面的；一条都没有时写成 `后台命令`）），`idle` 是 `○ 空闲`。不认识的值退回 transcript 末尾推出的状态。`idle` 仍会被「等你」和「等 N 个子 agent」盖掉。另外还有 `○ 思考`、`✓ 完成`，以及上面的 `⚙ 命令` / `⚙ 外部`。Grok 自己只有空闲和等你。
- **在做什么**：正在跑的工具和一小段参数（`Bash: git push…`、`Read provider_balance.py`、`Grep <pattern>`、`Agent: 派出 …`）；记录末尾有的话，忙着的会话仍用这段细节。`⚙` 行上是命令摘要（单行，表格里只截断一次）。思考，以及没有活着的子 agent 的空闲，是 `—`；主会话自己空闲、但还有没做完的子 agent 时写成 `等 N 个子 agent`（N 含嵌套，完成的和 `⚙` 行都不算，状态仍是 `○ 空闲`）；等你时是要你决定的那一行（和底部提醒同一份，不再重复「等你」）。时长在最右：进行中是 `14s` / `3m`，刚做完的带「前」。
- **排序**：等你 > 运行 > 思考 > 自己空闲但仍有活着的子 agent > 空闲。子树里更紧急的算在会话头上，做完的不抬优先级；下面有 `⚙` 行的会话按运行排。一屏放不下时，多出来的收成一行「…还有 N 个会话」。
- **过滤**：`SEE_BALANCE_SESSIONS` 是逗号分隔的子串（环境变量或 `~/.see-balance.env`）。会话的目录里含有其中任一个（不区分大小写）才显示；没设或空着就全部显示。`--watch` 和 `--sessions` 都认。设了的话标题会写出过滤词，例如 `SEE_BALANCE_SESSIONS=Agent24` 时是「会话 · Agent24 · …」。
- 列宽随终端变：名称和「在做什么」分掉剩余宽度，时长右对齐。用量页右下角那只宠物的逻辑不变。
- `Tab` 和数字键在两页里都照旧：切到在等你的那一框、在宠物上做决定。
- 只看一眼、不进 `--watch`：`python3 provider_balance.py --sessions`（不查余额）。

## 自动更新

每 10 分钟查一次上游 [`main` 分支](https://github.com/jhfnetboy/see-balance/blob/main/provider_balance.py)上的 `__version__`，比本地新就：

1. 先下载到 `~/.see-balance/update/` 暂存（下载完会检查能否编译、有没有版本号，不完整就不用）；
2. `--watch` 里宠物举牌弹出升级选项（宠物藏起来时底部也有同样一行）：

   ```
    .---------------------------.
   ( 新版本 v1.3.0！u 立即升级 )
   ( k 跳过本次 · n 不要提醒   )
    '---.-----------------------'
   ```

   - **`u` 立即升级**：装好后自动重启，旧版本留一份 `provider_balance.py.bak`
   - **`k` 跳过本次**：先收起来，下次刷新再提醒
   - **`n` 不要提醒**：这个版本不再提醒；出了更新的版本，或重启后，才会再弹
3. 一次性查询时在末尾提示，运行 `--update` 安装。

从 see-balance 的 git checkout 里直接运行时，只读上游的版本号、提示 `git pull`，不会暂存或覆盖工作区。

- `--watch` 期间在后台定时查，不等余额刷新；多个终端共用检查时间，一般不会叠加请求（几个终端恰好同时到点时可能各查一次）。上游没变时带 ETag 只拿到一个 304，不重复下载。
- 没查成（断网、上游内容不完整）时 10 分钟后再试；`--update` 失败时退出码为 1。
- `--json` / `--compact` 是给脚本用的：不联网查更新，输出里也没有更新相关字段。
- 暂存目录必须是你自己的、别人写不进的目录（`SEE_BALANCE_STATE` 指到 `/tmp` 这类共享目录时不会暂存）。
- 另一个终端已经装好更新的版本时，旧进程不会再装回暂存里的较低版本；上游回滚后，暂存里的高版本会被丢弃。

> 维护者注意：要推给用户的改动，合入前把 `provider_balance.py` 顶部的 `__version__` 调大，否则已安装的副本不会提示更新。

## Claude 宠物

完整视图右下角有一只 ASCII 宠物（猫 / 兔子 / 小熊，按 `s` 切换，选择记在 `state.json` 里），按 **Claude** 的用量换情绪，优先级从高到低：

| 情绪 | 什么时候 |
|---|---|
| 叫你 | 有 Claude Code / Grok 会话在等你确认或回复（见「会话提醒」），排在最前面 |
| 升级 | 有下载好的新版本：举牌弹出升级选项，排在用量情绪前面，选完就让开 |
| 工作中 | 有 Claude Code / Grok 会话正在干活（跑工具或命令、思考、等子 agent）：宠物敲键盘，气泡每 4 秒轮到下一个会话，写着项目、标题和在做什么。用量情绪轮到说的时候先让给它，其余时间代替日常小动作。只在用量页、宠物开着时每 5 秒扫一次会话，`SEE_BALANCE_SESSIONS` 过滤同样生效 |
| 开心 | 7d 周额度用完（≥ 99.5%） |
| 献爱心（提醒休息） | 7d 按当前进度预计到期用量 > 120%（`照这样到期要用 130% 啦 ♥`）；或 5h 已用满；或按实测速率 5h 会在重置前见底。只提醒，换哪家看底下的调度建议 |
| 生气 | 7d 窗口重置时，上一周最后用量 < 90%（重置后 12h 内） |
| 冲刺 | 7d 不到 24h 就重置，照现在的速度到期还会剩 ≥ 20%：`剩 45% 要过期啦，试试 Opus？` |
| 鼓励 | 7d 预计到期用量 ≤ 75% |
| 日常 | 其它情况：每隔几秒随机发呆、摇尾巴、东张西望、打哈欠、舔爪、伸懒腰、睡觉 |

- 用量情绪（献爱心、生气、冲刺、鼓励）往往一挂好几天，所以不一直显示：变了先说 20 秒，之后每 3 分钟再说 10 秒，其余时间做日常小动作。叫你、升级不受影响。
- 宠物优先贴着终端右下角；那几行的正文太宽时，就近往上找一块空位；哪儿都放不下时会隐藏，并在 footer 下提示需要多宽的终端。
- 一次性查询时显示静态的一帧；`--compact`、`--json` 和管道输出不显示宠物。
- “生气”要知道上周最后的用量，所以会在 `state.json` 的 `pet` 段记下 Claude 7d 窗口的位置。
- 画风参考 [ts-animal](https://github.com/ts-animal/ts-animal)（MIT）的颜文字动物，帧为本项目自绘。

## 输出示例

![screenshot](screenshot.jpg)

每个 provider 显示进度条与节奏分析：
- **5h used / 7d used** — 各窗口用量
- **进度应达** — 日、周额度从各自的重置时刻开始累计。按本机时间，每天 00:00–08:00 分配当天目标的 20%，08:00–24:00 分配 80%，各时段内均匀分配。实际用量与目标的差值显示为「多用」「少用」或「持平」。
  - 例如周额度在零点重置，第一天 08:00 应达周额度的 2.9%，12:00 应达 5.7%，次日零点应达 14.3%。如果每周在 08:00 重置，第一天到午夜就应达 11.4%。
- **节奏评估** — 🟢 节奏正常 / 🟡 偏快需注意 / 🔴 超速需节约 / 🔴 偏慢可加速。已过时间按实际时长显示。日、周额度的到期用量按「已用百分比 ÷ 应达比例」推算，周额度的见底时间和调度建议也采用同一作息。5h 窗口仍按实际时长推算。
- **实测消耗** — 从历史快照算出的真实速率：`+1.4%/h`（额度窗口）或 `¥0.69/h`（DeepSeek 现金）；紧跟在哪个窗口（5h / 7d）下面，说的就是哪个窗口
- **建议** — 把速率翻译成结论：**能不能撑到重置**（`⚠ 2.6h 后见底，比重置早 56h`）或在闸门内（`今日将花 ¥13.52（闸门 ¥9.00 ⚠ 会超）`）
- **增量消费** — 两次查询之间的新增消费
- **🧭 调度建议** — 把几家订阅（Claude / Codex / Grok 主池）的 7d 窗口放一起看，只在有话可说时出现：
  - `⚠` 某家照这样到期要超 120%，或 `⛔` 周额度 / 5h 额度用光 → 推荐一家有余量的订阅试试（快重置还剩很多的优先，其次看到期能空出多少）
  - `⏰` 不到 24h 就重置、照现在的速度会空着 ≥ 20% → 建议放开用：高 effort、最强模型、`/fast` 加速、多开并行 agent
  - `💤` 预计到期只用 ≤ 75% 且还剩 ≥ 30% → 建议多给它点活儿
  - 「有余量」指：还剩 ≥ 30%，同池 5h 不紧（< 80%，且照近期实测速度、或开窗以来的速度，不会在 5h 重置前用完；Codex 的 5h 没有历史记录，只看开窗以来的速度），并且是 `⏰` / `💤`，或窗口刚开（知道重置时间）、用量 ≤ 5%
  - 离 7d 重置不到 15 分钟的池不出 `⏰` / `💤`，也不会被推荐（马上就是新窗口）；5h 紧的池同样不出 `⏰` / `💤`

  ```
  🧭 调度建议
     ⚠ Claude 照这样到期要用 130% → 要不试试 Grok？还剩 99%，5d17h 后重置，人家也很强哦
     ⛔ Codex 周额度用完了，4d19h 后重置 → 要不试试 Grok？还剩 99%，5d17h 后重置，人家也很强哦
  ```

`--compact` 每行末尾会带速率后缀：`⇣+1.4%/h≈3h`（按此速率还有 3h 见底）。

## 状态缓存

用量快照保存在 `~/.see-balance/state.json`，用途：
- `history` 数组：每次查询追一条样本（保留 14 天 / 4000 条），**实测消耗速率就从这里算** —— 跨重启、跨终端都不断（重启进程不会丢速率）。
- `daily_baselines`：每天首次查询时记录的各窗口用量。「进度应达」只依赖窗口长度、重置时刻和当前时间。

可用环境变量：

| 变量 | 作用 |
|---|---|
| `SEE_BALANCE_STATE` | 换一个 state 文件（测试 / 多账号） |
| `SEE_BALANCE_SESSIONS` | 会话页只显示目录里含这些子串的会话（逗号分隔，不区分大小写）。例：`SEE_BALANCE_SESSIONS=Agent24`。空着显示全部 |
| `SEE_BALANCE_UPDATE` | 设成 `0` 关掉每日更新检查 |
| `SEE_BALANCE_UPDATE_URL` | 换一个更新源（测试用） |
| `SEE_BALANCE_CLAUDE_SETTINGS` | `--install-hooks` 改哪个 settings 文件（默认 `~/.claude/settings.json`，测试用） |
| `SEE_BALANCE_CNY_DAILY_CAP` | DeepSeek 当日人民币闸门（例 `9`），设了就会给「安全 / 会超」判定 |
| `SEE_BALANCE_CODEX_REMOTE` | 远程 Codex 额度，`[label=]user@host`，逗号分隔多台。查询在远程执行，token 不离开那台机器。没设则关闭 |
| `HTTPS_PROXY` | 访问 api.deepseek.com / chatgpt.com 的代理 |

速率的可信度取决于采样密度：`--watch 15` 下几小时内就很准；只跑两次相隔 1 分钟是看不到速率的（跨度 < 3 分钟直接不出值，避免噪声）。

## 更新

装好的副本会自己更新：`--watch` 运行时每 10 分钟查一次上游 `main`，有新版本时宠物弹出升级选项，按 `u` 装好并自动重启（详见「自动更新」）。也可以随时手动：

```bash
python3 ~/bin/provider_balance.py --update    # 马上检查并安装最新版
python3 ~/bin/provider_balance.py --version   # 看当前版本
```

从源码装：`git pull` 后运行 `bash install.sh`。

### 版本记录

| 版本 | 内容 |
|---|---|
| 1.9.3 | 日、周额度按本地作息分配目标并预测用量，远程 Codex 和 Gemini 周额度也显示「进度应达」 |
| 1.9.1 | 支持从 `~/Dev/.env` 读取 DeepSeek API 密钥，移除 OpenCode 查询和显示 |
| 1.9.0 | 远程 Codex 额度：`SEE_BALANCE_CODEX_REMOTE` 经 ssh 在那台机器上查 wham/usage，token 不拷到本机；完整视图和紧凑视图各加一块。没设则和以前一样 |
| 1.8.0 | 宠物轮播工作中的会话：用量页有 Claude Code / Grok 会话在跑工具、思考或等子 agent 时，宠物敲键盘，气泡每 4 秒换一个会话，显示项目、标题和在做什么 |
| 1.7.0 | Slack 提醒：`--watch` 发现有事等你超过 60 秒（`SEE_BALANCE_SLACK_DELAY` 可改）就用 Incoming Webhook（`SLACK_WEBHOOK_URL`）发一条，只写谁在等、等哪一类，不带问题、命令和提醒正文；每条只发一次；`--slack-test` 测试 webhook |
| 1.6.0 | 外部提醒：别的本机程序往 `~/.see-balance/notices/` 放 JSON，宠物可以叫你（alert）或只在底部显示状态（status）；按键动作只来自你自己的 `~/.see-balance/actions.json`，提醒文件里不能带命令 |
| 1.5.0 | `--watch` 按 `t` 切换「用量 / 会话」。会话页用一张进程表列出进行中的 Claude Code 会话和它派出的子 agent（Grok 只有会话本身），能看到状态、在做什么、时长；`SEE_BALANCE_SESSIONS` 按目录过滤；`--sessions` 只画一帧、不查余额 |
| 1.4.0 | 会话提醒显示决策内容（问题和选项、命令 / 文件、计划标题）和会话标题，宠物气泡依次轮播；`--watch` 里可以直接在宠物上做决定（数字选选项、1 允许 / 2 拒绝、Tab 换会话），决定交回对应的会话继续执行；Claude 的 5h / 7d 实测消耗和建议各自紧跟在自己那个窗口下面；宠物的用量提醒不再一直挂着（先说 20 秒，之后每 3 分钟说 10 秒），劝歇只提醒、不再推荐别家 |
| 1.3.0 | 支持 OpenCode 的 Anthropic API key：验 key 是否可用，按 opencode 本地记录统计今天 / 7 天 / 30 天花费；配 `ANTHROPIC_ADMIN_KEY` 后显示 key 的过期时间 |
| 1.2.2 | README：更新方式与版本记录 |
| 1.2.1 | 每 10 分钟检查一次更新（`--watch` 期间后台检查，带 ETag，上游没变只回 304） |
| 1.2.0 | Claude 宠物（升级选项、会话提醒）、跨订阅调度建议、自动更新 |
| 1.1.0 | 支持 Grok (xAI) 余额与周用量 |
| 1.0.0 | 支持 Antigravity (AGY)、用量节奏建议 |
