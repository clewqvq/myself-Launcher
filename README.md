# Minecraft Launcher

一个以拟态柔和阴影为主体、动态玻璃为点缀的极简 Minecraft 启动器，使用 HTML/CSS/JavaScript 构建界面，Python + PyWebView + PyInstaller 打包为 Windows 桌面程序。支持多版本管理、模组下载与本地内容管理、正版登录、外观个性化，以及带进度反馈的一键启动。

## 功能

- 导入多个游戏文件夹，按导入顺序展示文件夹与版本，支持版本重命名和切换
- 下载原版、Fabric、Forge、NeoForge，使用 BMCLAPI / 官方多源回退与 SHA1 校验
- 搜索并下载模组、光影、材质包；支持中文关键词、MC 百科译名、游戏版本/加载器/模组版本选择
- 下载前使用 Windows 原生文件夹选择器，可保存到当前版本对应目录或自定义位置
- 模组、光影、材质包本地管理：查看详情、禁用（`.disabled`）和删除到 Windows 回收站
- 崩溃日志中心：按日期和游戏版本查看 `crash-reports` 与 `logs`，原样查看/导出日志并显示基于日志证据的处理建议
- 启动前预检：检查 Java、内存、必要文件、加载器和本地内容状态，阻断项可在确认后强制启动
- 下载兼容性提醒、取消下载、进度环和游戏进程控制
- Microsoft 正版登录与退出，使用正版玩家名、头像和令牌启动游戏
- 设置 Java 路径、启动内存、默认版本、深色模式和自定义壁纸
- 外观个性化：按钮/面板透明度、面板模糊、阴影强度、圆角、强调色、动效速度、背景色调、壁纸遮罩与模糊
- 极简拟态玻璃界面，支持浅色/深色主题、动态玻璃模糊与窄屏布局

## 正版验证说明

正版验证使用 Minecraft 官方客户端 ID 完成设备码登录，不需要额外注册 Azure 应用，也不需要向 Mojang 单独申请 Minecraft API 权限。验证时需要该微软账号已购买 Minecraft Java 版。

## 运行

使用下方打包命令生成 `dist\MinecraftLauncherFixed\MinecraftLauncherFixed.exe` 后运行。

## 数据位置与更新启动器

本地数据默认保存在程序目录同级的 `MinecraftLauncher-Data` 文件夹：

```text
dist\
├── MinecraftLauncherFixed\ 程序目录
└── MinecraftLauncher-Data\ 本地数据目录
```

该目录包含设置与个性化、导入文件夹、正版账号与头像、壁纸、译名和内容搜索缓存、日志、自动装配的 Java 运行时、回收站暂存以及默认 Minecraft 游戏目录。

更新启动器时，只替换 `MinecraftLauncherFixed` 程序目录，保留同级的 `MinecraftLauncher-Data` 不动；删除旧程序目录不会删除启动器数据。

可以通过环境变量 `MCL_DATA_DIR` 自定义数据目录，支持绝对路径或相对路径。

首次从旧版本升级时，启动器会自动迁移 `%APPDATA%\MinecraftLauncher` 中的数据。迁移成功后旧目录会继续保留作为备份，确认新数据正常后可手动删除。

本仓库只包含启动器代码与程序资源，不包含任何本地数据目录或账号数据。

## 开发者：数据兼容

| 变更类型 | 接入方式 | 是否提升 schema |
| --- | --- | --- |
| 新增设置字段 | 在 `_settings_defaults()` 中补默认值，现有 `defaults.update(saved)` 会保留用户值 | 否 |
| 新增缓存或子目录 | 从 `self.config_path.parent` 派生路径，并在需要时创建目录 | 否 |
| 修改 `config.json` 结构 | 注册 `MIGRATIONS[当前版本]` 迁移函数并提升 `CURRENT_SCHEMA_VERSION` | 是 |
| 移动数据目录 | 比较标记中的 `data_root`，目录内绝对路径会自动重映射 | 否 |
| 读取旧 `{"version": 1}` 标记 | 按 schema 1 兼容，不重复执行旧数据整体迁移 | 否 |

## 打包

```powershell
.venv\bin\python.exe -m PyInstaller --noconfirm --clean --onedir --windowed --name MinecraftLauncherFixed --add-data "index.html;." --add-data "styles.css;." --add-data "js;js" --add-data "assets/player-avatar.png;assets" launcher.py
```

## 发布安全

每次推送到 GitHub 前会通过本地 `pre-push` 钩子运行 `release_check.py`，检查已跟踪文件里是否包含玩家名、UUID、GitHub 令牌、本地配置、日志或头像缓存。当前项目已启用 `.githooks`。

## 自动发布

推送 `v*` 标签（例如 `v1.0.0`）会触发 GitHub Actions：在 Windows 上运行发布检查、使用 PyInstaller 构建 `--onedir` 版本，并创建附带 `MinecraftLauncher-windows-x64.zip` 的 GitHub Release。

## 许可证

本项目使用 MIT License，详见 [LICENSE](LICENSE)。

## 设计语言

界面统一采用拟态柔和阴影与动态液态玻璃。颜色、表面、阴影、圆角和动效分别复用 `--glass-*` / `--liquid-*`、`--shadow-*`、`--radius-*`、`--motion-*` 与 `--ease-*` token；浅色和深色主题只覆盖这些语义变量，按钮、面板和自定义透明度继续由 `--btn-alpha`、`--panel-alpha`、`--panel-blur` 等个性化变量控制。

新增浮层或按钮时应复用现有 `.glass-surface` 材质、`--overlay-scrim` 遮罩和统一的 focus / disabled / motion 规则，不直接写近黑背景、固定透明度或独立动效时长。主按钮与角标保留更强的 primary glass 视觉权重，普通按钮沿用拟态 hover 与通用弹簧反馈。

整合包导入支持 Modrinth `.mrpack` 与 CurseForge 导出 `.zip`：先解析预览，再原子下载、校验 SHA1、应用覆盖文件并加入现有版本列表。
