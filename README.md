<div align="center">

# 🕰️ chat-emotion-timeline

**把导出的聊天记录，变成一份有证据的情感时间线报告。**

分阶段 📊 · 算指标 🧮 · 核对原话 🔍 · 生成自包含 HTML 🎨

[![License](https://img.shields.io/badge/license-MIT-2ea44f.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](#)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-c2456a.svg)](#安装)
[![Stars](https://img.shields.io/github/stars/new-bb/chat-emotion-timeline?style=social)](https://github.com/new-bb/chat-emotion-timeline)

</div>

> 🧩 A portable Agent Skill — plain `SKILL.md` + Python standard-library scripts.
> Drop it into the skills directory of Claude Code, Codex, Cursor, WorkBuddy, or any agent that reads `SKILL.md`.
> No harness lock-in, no third-party dependencies, no network calls. 🌐🚫

---

## ✨ 它能回答什么

| 问题 | 看什么 |
|---|---|
| 🎭 对方的态度在哪些时间点变了？ | 质变点 + 触发事件 + 前后原话 |
| 📮 谁更主动？ | 每日首条、会话发起、断联后谁先回来 |
| ⏱️ 回复节奏如何？ | 延迟、字数、语音、撤回、谁收尾、谁说晚安 |
| 💗 情绪投入的峰值在哪？ | 两种“在乎”是不是一回事 |
| 🧭 对方到底把我放在什么位置？ | 假设 + 支持/反对证据 + 置信度 |

它**不做**什么：不读心 🙅 · 不诊断 🩺 · 不替你做决定 ⚖️ · 不替你编一个想要的答案 🫥

---

## 📸 报告预览

![报告示例](docs/preview.png)

> 🧪 上图是用**虚构数据**生成的示例报告，版式与真实报告一致；完整示例见 [`docs/demo-report.html`](docs/demo-report.html)（所有姓名、日期、原话均为编造）。

---

## 🚀 快速开始

```bash
# 1️⃣ 安装（自动检测本机 harness）
git clone https://github.com/new-bb/chat-emotion-timeline.git
python chat-emotion-timeline/scripts/install.py

# 2️⃣ 把聊天记录交给助手
#    说一句：「用 chat-emotion-timeline 分析这份聊天记录」

# 3️⃣ 或者自己跑流水线
python scripts/parse_chat.py chat.txt --out msgs.json --me 我 --other 对方
python scripts/analyze.py msgs.json --out stats.json --periods periods.json
python scripts/verify_quotes.py content.json msgs.json --strict
python scripts/build_report.py content.json stats.json --out report.html
```

> 💡 只依赖 Python 3 标准库，无需 `pip install` 任何东西。Windows 上用 `python`，其他平台用 `python3`。

---

## 🧭 工作流

```mermaid
flowchart LR
    A["💬 聊天记录 txt / csv"] --> B["🧹 parse_chat.py"]
    B --> C["🗂 msgs.json"]
    C --> D["📈 analyze.py"]
    D --> E["📊 stats.json"]
    E --> F["🔎 show.py 精读关键窗口"]
    F --> G["✍️ content.json"]
    G --> H{"🔍 verify_quotes.py"}
    H -- "0 missing ✅" --> I["🎨 build_report.py"]
    H -- "MISSING ❌" --> G
    I --> J["🕰️ report.html"]
```

1. **解析** — 自动识别 4 种常见导出格式，多行消息合并，输出统一 `msgs.json`
2. **量化** — 月度序列、阶段指标、断联复联、关键词命中
3. **精读** — 只看 `keyword_hits` / `gaps` / `top_days` 指向的关键窗口，不通读大文件
4. **写作** — 按 8 节结构写 `content.json`（结论先行 → 时间线 → 五维 → 记分牌 → 假设 → 模式 → 建议 → 原话索引）
5. **校验** — 每条引用回原文核对，抓拼接、漏字、说话人错位
6. **渲染** — 内联 CSS + 内联 SVG，离线可看，可直接打印成 PDF

---

## 📦 安装

技能目录是标准的 `SKILL.md` + `scripts/` + `references/`，与 harness 无关。

### 🅰️ 自动安装（推荐）

```bash
python scripts/install.py                            # 自动装到检测到的 harness
python scripts/install.py --list                     # 查看已知 harness 与检测结果
python scripts/install.py --harness claude-code,codex,cursor
python scripts/install.py --all                      # 所有已知 harness（用户级）
python scripts/install.py --scope project --harness claude-code
python scripts/install.py --target ~/.some-harness/skills
python scripts/install.py --dry-run                  # 只看会装到哪
python scripts/install.py --uninstall --harness cursor
```

### 🅱️ 手动放置

把整个仓库复制（或软链）到目标 harness 读取 `SKILL.md` 的 skills 目录，目录名保持 `chat-emotion-timeline`：

| Harness | 用户级 | 项目级 |
|---|---|---|
| 🟠 Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| ⚫ Codex CLI | `~/.codex/skills/` | `.codex/skills/` |
| 🔵 Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| 🔷 Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` |
| ⚪ OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |
| 🟢 WorkBuddy | `~/.workbuddy-ai/skills/` | `.workbuddy-ai/skills/` |
| 🟣 Windsurf | `~/.windsurf/skills/` | `.windsurf/skills/` |
| 🧩 其他 | 放到该 harness 读取 `SKILL.md` 的目录 | 同左 |

> ⚠️ 各 harness 对 skills 的支持仍在演进，路径以官方文档为准；`install.py --list` 只列出常见位置，不会自动修改任何配置文件。

### 🅲 不支持 skills 的 harness

- 📄 读 `AGENTS.md` 的（如 Codex 的仓库级指令）：仓库根目录已提供 `AGENTS.md`，指向 `SKILL.md`
- 💬 只接受对话的：把 `SKILL.md` 全文贴给助手，并让它按里面的工作流执行
- 📁 也可以把仓库直接作为工作目录，让助手读 `SKILL.md` 后调用 `scripts/` 下的脚本

---

## 💬 从微信直接导出（Windows · 可选）

微信官方没有「导出成 txt」的功能，只有加密备份 🔐。本技能提供一个可选适配层 `scripts/wechat_export.py`：按需把 MIT 协议的开源后端 [`zmairc/wechat-chat-export`](https://github.com/zmairc/wechat-chat-export) 克隆到本机用户目录（**不随本仓库分发**），导出后自动转成技能使用的 `msgs.json` 与规范 txt。

```bash
python scripts/wechat_export.py --setup          # 克隆后端到 ~/.chat-emotion-timeline/vendor/
python scripts/wechat_export.py --list           # 列出会话与消息条数
python scripts/wechat_export.py --friend "张三" --out D:/chat_export/zhangsan --no-media
python scripts/analyze.py D:/chat_export/zhangsan/msgs.json --out stats.json
```

- 🪟 需要 Windows 10/11、**微信 4.x 保持运行并登录**（4.1 之后数据库密钥只在进程内存里）、Python 3.10+、git
- 🔄 已用其他工具导出的 `chat.csv` 可用 `--convert` 直接转换
- 🧹 导出目录含明文聊天记录，后端 `work/` 含密钥缓存（DPAPI 加密）；**用完请删除，不要提交到 Git**
- 🙋 只能导出**你自己登录的账号**；第三方导出工具处于平台规则灰色地带（PyWxDump 已被下架），是否使用请自行评估

详细说明、转换规则与备选工具见 [`references/wechat-export.md`](references/wechat-export.md)。

---

## 🗂️ 目录

| 路径 | 作用 |
|---|---|
| 📜 `SKILL.md` | 技能入口与工作流（Agent Skills 标准格式） |
| 🤖 `AGENTS.md` | 给读取仓库级指令的 harness 的入口说明 |
| 🧹 `scripts/parse_chat.py` | 解析 txt，自动识别 4 种常见导出格式，合并多行消息 |
| 📈 `scripts/analyze.py` | 月度序列、阶段指标、断联复联、关键词命中 → `stats.json` |
| 🔎 `scripts/show.py` | 按日期窗口或关键词打印原文，避免通读大文件 |
| ✅ `scripts/verify_quotes.py` | 每条引用回原文核对，抓拼接、漏字、说话人错位 |
| 🎨 `scripts/build_report.py` | `content.json` + `stats.json` → 自包含 HTML（内联 CSS / SVG） |
| 🧰 `scripts/install.py` | 把技能复制到一个或多个 harness 的 skills 目录 |
| 💬 `scripts/wechat_export.py` | 可选：从微信 4.x 导出聊天并转为 `msgs.json`（依赖本地克隆的 MIT 后端） |
| 📚 `references/playbook.md` | 分析框架：阶段划分、五个维度、四个假设、10 个常见误读 |
| 🧾 `references/report-schema.md` | `content.json` 块结构说明 |
| 📄 `references/export-formats.md` | 导出格式、占位符、解析排错 |
| 💬 `references/wechat-export.md` | 从微信直接导出：用法、转换规则、合规与隐私 |
| 🖼️ `docs/demo-report.html` | 虚构数据的示例报告（版式演示） |
| 📸 `docs/preview.png` | README 预览图 |

---

## 🖼️ 报告长什么样

一份 8 节的 HTML 报告：

> 🏁 结论先行 → 📊 月度全景图 → 🕰️ 时间线（每段含判词、数据、正文、原话）→ 🎭 五维分析 → 🏅 分阶段记分牌 → 🔮 四个假设 → 🧩 你的模式与建议 → 📎 原话索引与数据口径

图表是内联 SVG，离线可看，可直接打印成 PDF 🖨️。

---

## 🔒 数据与隐私

- 🏠 **全程本地**：所有解析和统计都在本机完成，脚本不联网、不上传任何内容
- 🧪 **仓库无真实数据**：文档中的名字、日期、数字均为示例；示例报告与预览图均为虚构
- 🚫 **报告别提交**：生成的报告包含私人对话，请勿提交到公开仓库。`.gitignore` 已排除 `*.txt`、`msgs.json`、`stats*.json`、`content.json`、`*.html`
- 🧹 **导出目录用完即删**：微信导出目录与后端 `work/` 含明文数据

---

## ⚠️ 已知限制

- 🔇 `[语音]` `[图片]` `[视频]` `[分享]` 只有占位符，内容无法分析，只能统计“何时、多频繁”
- ↩️ 撤回只留下系统提示，看不到撤回内容
- 👥 仅支持一对一聊天；群聊会把多人合并为 `other`，不建议使用
- 🗑️ 导出文件不包含已删除消息，最后一条消息也未必是关系的终点

---

## 📄 License

[MIT](LICENSE) © 2026 chat-emotion-timeline contributors

<div align="center">

**如果它帮你省下了一次凌晨三点的自我怀疑，点个 ⭐ 就行。**

</div>
