# 微信朋友圈点赞助手

自动给新朋友圈点赞，也能为指定好友补赞。后台运行，不占用鼠标键盘。

**运行不使用 AI，无需 AI API Key，不消耗模型 Token。**

**当前版本 v1.22 · Windows 64 位 · 适配微信 4.2.1.11**

[下载 Windows 程序](https://github.com/bokgb/wechat-moments-monitor/releases/download/v1.22/wechat-moments-monitor-v1.22-windows-x64.zip) · [查看更新说明](https://github.com/bokgb/wechat-moments-monitor/releases/tag/v1.22)

## 功能

- **自动点赞** — 监控好友的新朋友圈，可设置不点赞名单。
- **随机延迟** — 默认等待 1～120 分钟，可调整。
- **启动补查** — 默认补查最近 24 小时，支持设置为 1～168 小时。
- **指定好友补赞** — 支持最近一年、30 天、90 天、全部可见或自定义日期。
- **断点继续** — 保留未完成计划，重新打开后可以继续处理。
- **记录与统计** — 查看今日和累计点赞数，以及发布、检测、计划和确认时间。
- **避免重复点赞** — 已点赞的动态会跳过，结果不明确的任务保留待核对。

## 界面预览

查看运行状态、点赞统计和待处理任务。

![朋友圈助手总览](docs/images/overview.jpg)

<details>
<summary>任务记录</summary>

按好友、状态和日期查找记录，查看每条任务的进度。

![朋友圈助手任务记录](docs/images/records.jpg)

</details>

<details>
<summary>指定好友补赞</summary>

选择好友与时间范围，预览后开始补赞。

![朋友圈助手指定好友补赞](docs/images/friend-backfill.jpg)

</details>

截图中的姓名和内容已打码。截图来自 1.18，当前版本沿用相同的主要操作方式。

## 下载与使用

1. 下载 [Windows 程序压缩包](https://github.com/bokgb/wechat-moments-monitor/releases/download/v1.22/wechat-moments-monitor-v1.22-windows-x64.zip)，完整解压。
2. 登录电脑版微信 **4.2.1.11**，并在电脑版打开过朋友圈。
3. 进入 `MomentsMonitor` 文件夹，运行 `朋友圈后台监控助手.exe`。
4. 在设置中选择账号，检查补查范围和随机等待时间，然后点击“开始监控”。

解压后即可使用，无需安装 Python。请保留同目录的 DLL、`_internal` 和其他文件。

程序打开时处于停止状态，手动开始后才运行。暂停时点击“暂停”或在助手窗口按 F8。电脑、微信和助手需要保持运行。

GitHub 的“Code → Download ZIP”下载的是源码，直接使用请下载上面的 Windows 程序包。

### 指定好友补赞

1. 打开“指定好友补赞”，点击“读取好友”，搜索并选择好友。
2. 选择时间范围，点击“预览朋友圈”。
3. 检查结果后点击“开始补赞”。
4. 暂停或重新打开后，可点击“继续补赞”。

时间范围按朋友圈的发布时间筛选。只有账号当前可见且接口能返回的动态可以处理，隐藏或已删除的内容无法读取。未取到原动态时保留任务等待重试。

## 版本与更新

当前仅支持已核对的微信 **4.2.1.11**，程序会同时核对版本和文件。微信升级后可能需要更新助手。

| 微信版本 | 对应助手版本 |
| --- | --- |
| 4.2.1.11 | [1.22](https://github.com/bokgb/wechat-moments-monitor/releases/tag/v1.22) |
| 4.2.0.53 | [1.20](https://github.com/bokgb/wechat-moments-monitor/releases/tag/v1.20) |
| 4.2.0.13 | [1.19](https://github.com/bokgb/wechat-moments-monitor/releases/tag/v1.19) |
| 4.2.0.9 | [1.18](https://github.com/bokgb/wechat-moments-monitor/releases/tag/v1.18) |

更新前暂停并退出旧助手，备份程序旁的 `data` 文件夹，再迁移到新程序目录。设置和未完成任务会保留。请只运行一个助手副本。

这是独立于微信官方的项目，使用非官方接口适配。目前完成了本机验证，其他电脑和长期运行的兼容性仍需验证。

## 数据保存

设置、任务记录、日志和补赞预览保存在程序旁的 `data/`。程序没有向第三方上传好友或朋友圈内容的功能，微信的刷新与点赞仍通过微信服务完成。

分享程序时请使用 Releases 中的干净安装包，保留自己的 `data/` 文件夹。

## 开发与源码

更多内容见 [使用说明](docs/使用说明.md) 和 [实现说明](docs/实现说明.md)。

<details>
<summary>从源码构建</summary>

需要 Windows x64、Python 3.12，以及 Visual Studio C++ Build Tools 的“使用 C++ 的桌面开发”组件。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tools\check_ui_hidden.py
.\.venv\Scripts\python.exe tools\audit_source.py
.\.venv\Scripts\python.exe tools\build.py
```

构建结果位于 `dist/MomentsMonitor`。也可在 GitHub Actions 的成功构建中下载 `MomentsMonitor-windows-x64`。

</details>

## 许可证

采用 [Apache License 2.0](LICENSE)。第三方来源及许可见 [NOTICE](NOTICE) 和 [LICENSES](LICENSES)。
