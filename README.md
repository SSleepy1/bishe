# 阿卡胡拉 Q3｜公司交接

当前版本：**2026-11-27**。这是 Q3 美术工程，未接入 Unity 玩法。最新正式场景是 BU 残机抢修版；疏林、孔雀蓝工布和地表变化仍是独立提案。

## 如何拿到完整工程

1. 打开本仓库的 [Q3 美术交接 Release](https://github.com/SSleepy1/bishe/releases/tag/q3-handoff-20261127)，下载 `akahualla-q3-20261127.zip.gpg`（不是 GitHub 自动生成的 Source code）。仓库公开，完整工程因此加密分发，口令由交接人单独提供。
2. 用 GnuPG 解密：`gpg --output akahualla-q3-20261127.zip --decrypt akahualla-q3-20261127.zip.gpg`，在提示框输入口令。Windows 装了 Git for Windows 的机器可从 Git Bash 运行 `gpg`。拿到本地普通 ZIP 的人可跳过这步。
3. 解压 ZIP，打开 `akahualla-q3/scene/Q3-BU-RepairRoom.blend`。文件包含默认游戏相机和贴图；不依赖原开发机盘符。
4. [阅读详细交接文档](docs/HANDOFF.md)。下次先确认 `previews/before-after.jpg`，不要误把提案当成已落地的场景。

校验：Release 的 `archive-sha256.txt` 记录密文和解密后 ZIP 的 SHA-256，解压后的 `SHA256SUMS.txt` 用于逐件检查。Windows 可用 `Get-FileHash 文件名 -Algorithm SHA256`。

公开 Git 历史留文档、工具和交接记录；可编辑场景、资产库、角色动画、设计图与预览在完整包内。美术交接不意味着授权转发第三方 IP。此仓库不含 API 密钥、Unity 工作区历史或本机环境配置。
