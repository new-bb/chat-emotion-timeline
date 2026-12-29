# 从微信直接导出（Windows · 可选）

微信官方没有「导出成 txt / CSV」的功能：电脑版只提供「备份与迁移」（加密文件，只能恢复到微信里）和「收藏」。想把聊天记录变成可分析的文本，只能读本机已登录账号的本地数据库。

本技能**不捆绑**数据库解密代码，而是提供一个适配层 `scripts/wechat_export.py`：按需把 MIT 协议的开源项目 [`zmairc/wechat-chat-export`](https://github.com/zmairc/wechat-chat-export) 克隆到本机用户目录（不在本仓库内），调用它导出，再把结果转成技能使用的 `msgs.json` 与规范 txt。

## 前提

- Windows 10/11，已安装并登录 **微信 4.x**（`Weixin.exe`，数据库在 `xwechat_files/<wxid>/db_storage`）
- 微信保持运行：4.1 之后数据库密钥只存在于微信进程内存里，退出就拿不到
- Python 3.10+、git

## 用法

```bash
# 1. 安装后端（只克隆到 ~/.chat-emotion-timeline/vendor/，不进仓库）
python scripts/wechat_export.py --setup

# 2. 看有哪些会话（会显示备注/昵称、消息条数、wxid）
python scripts/wechat_export.py --list

# 3. 导出某个好友或群（默认 txt+csv，含图片/视频等附件；--no-media 只要文字）
python scripts/wechat_export.py --friend "张三" --out D:/chat_export/zhangsan --no-media

# 4. 导出结果目录里会有：
#    chat.txt / chat.csv           后端原始导出
#    chat_canonical.txt            本技能规范格式（可被 parse_chat.py 重新解析）
#    msgs.json                     直接喂给 analyze.py
python scripts/analyze.py D:/chat_export/zhangsan/msgs.json --out stats.json

# 已有别的工具导出的 chat.csv 时，可以跳过微信直接转换
python scripts/wechat_export.py --convert D:/old/chat.csv --friend "张三" --out D:/chat_export/zhangsan

# 后端离线自检（不读微信、不联网）
python scripts/wechat_export.py --selftest
```

`--friend` 支持备注、昵称、wxid 模糊匹配；命中多个时后端会要求选择（去掉 `--yes` 即可交互）。

## 转换规则

后端 `chat.csv` 的列为：`时间, 发送人, 是否本人, 类型, 内容, 引用, 附件`。转换时：

- `是否本人 = 是` → `who = me`，发送人记为 `我`
- 其余 → `who = other`，保留原发送人名字
- 空内容按类型补占位符（`[图片]`、`[表情]`、`[语音 3"]` 等）
- 引用回复追加一行 `[引用] ...`；附件追加一行 `[附件] ...`
- 时间戳统一为 `YYYY-MM-DD HH:MM:SS`

导出后的 `msgs.json` 与 `parse_chat.py` 的输出同构，后续 `analyze.py → show.py → verify_quotes.py → build_report.py` 流程不变。

## 隐私与合规

- **只能导出你自己登录的账号**。导出他人聊天记录可能侵犯公民个人信息，也可能违反平台规则；不要这么做。
- 后端全程在本机运行，不联网、不上传；它只读本机数据库文件与微信进程内存（`ReadProcessMemory`，不注入、不 hook）。
- 后端会在 `~/.chat-emotion-timeline/vendor/wechat-chat-export/work/` 留下密钥缓存（DPAPI 加密）和解密后的数据库副本，导出目录则是明文。**用完请删除**，不要提交到 Git，不要上传网盘。
- 这类工具处于平台规则的灰色地带：PyWxDump 已被律师函下架，Moect 也公开提示可能收到 DMCA 投诉。是否使用、是否在公开仓库分发，请自行评估风险。本仓库只保留适配层，不包含解密代码。
- 微信更新可能随时导致后端失效；`--selftest` 通过不代表你的微信版本一定兼容。

## 备选工具

| 工具 | 形态 | 说明 |
|---|---|---|
| `zmairc/wechat-chat-export` | CLI，MIT，纯 Python 标准库 | 本适配层的后端，支持微信 4.x，导出 HTML/TXT/CSV/媒体 |
| Moect | 桌面 GUI，GPL-3.0 | 支持 4.x，HTML/JSON/JSONL/TXT/CSV/Markdown/Excel，含朋友圈与表情包 |
| WeFlow-Lite | 桌面 GUI | 第三方工具，本项目未集成，导出格式需自行确认 |

任何工具导出的 txt / csv / json，只要整理成 `[时间] 说话人: 内容` 的逐行格式，都可以被 `parse_chat.py` 直接解析。
