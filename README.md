# 磁盘管家 DiskButler

## 启动

- Windows x64 只需 `DiskButler.exe` 一个文件。下载 ZIP 后先解压，打开其中的程序即可。
- Linux x64 解压后保留 `fonts` 文件夹，`DiskButler.png` 可用作启动器图标。在桌面会话运行 `./DiskButler`。当前包在 Ubuntu 24.04 的 X11 环境验证，需 glibc 2.38 或更新版本、X11 和常规桌面字体。Wayland 桌面遇到显示问题可在启用 XWayland 时尝试 `ZAN_GUI_PLATFORM=x11 ./DiskButler`。
- macOS Apple 芯片版本解压后为 `DiskButler.app`。核心文件系统、回收站、符号链接、原生 `libproc` 进程枚举及安全/优化测试套件已在 Apple Silicon macOS 上实测通过；发布包当前未经签名与公证。

## 从哪里开始

首次打开进入「优化中心」。先点「试玩特效」可以看机器人出拳，试玩不会清理文件。右上角可以关闭动效，Windows 还可以单独关闭命中音效。首次使用默认深色。点击标题栏的调色盘可直接选择皮肤，下次打开会沿用你的选择。

### 扫描、展开和粉碎

1. 在「优化中心」点「一键扫描」。扫描只读取缓存信息，按已检查的来源数展示进度。可以取消，扫描结束也不会自动清理。
2. 左侧勾选整类，或点「查看分类」切换。右侧可勾选某个浏览器或系统缩略图，点「展开」逐个勾选缓存文件。每页显示五个文件，点「位置」查看路径。收起、翻页和切换分类都保留选择。横线表示只选中了部分文件。
3. 顶部显示已选文件数和容量。「全不选」取消全部勾选，「恢复推荐」重新选中本次扫描命中的旧缓存。「暂不清理」或离开页面会丢弃本次清单。
4. **点击「一键粉碎」即确认永久删除已选缓存。** 蓄力约 1.5 秒，期间点「停止优化」可取消。清理开始后，停止仅中止剩余任务，已经删除的缓存无法恢复。结果按成功删除的文件大小相加，实际磁盘可用空间的变化可能不同。

首页一键扫描会检查最后修改超过七天的四大类可再生旧缓存：**浏览器缓存**（Chrome、Edge、Firefox、Safari、Arc、Brave 等网页/字节码/GPU 缓存）、**系统与应用缓存**（缩略图、用户临时文件、显卡着色器缓存、常用桌面客户端缓存、崩溃诊断转储）、**开发与包缓存**（Homebrew、npm、Yarn、Bun、pnpm、pip、uv、Go、Xcode DerivedData、Cargo、Gradle、Zig 等下载与构建缓存）以及 **编辑器与 IDE 缓存**（VS Code、Cursor、Windsurf、JetBrains / Android Studio 缓存与旧日志）。清理时会再次核对所选路径、文件属性、大小和修改时间（精确到秒），扫描后新出现的路径不会加入清单。软件后续可能按需重新下载网页/包资源或重建编译缓存。

首页不会清空回收站、整理或搬动个人文件、修改启动项或系统设置。未识别的文件、嵌套子目录、符号链接和只读文件会保留。粉碎是视觉效果，不提供数据覆写或安全擦除功能。

### 需要检查更多项目时

在「垃圾清理」中点「开始体检」，可以按类别展开或收起清理规则。手动体检范围更广，支持临时目录、日志等平台专属项目。手动清理按勾选的规则执行，先点「预览清理」核对处理范围。需要按文件精确挑选旧缓存时，点「按文件挑选」回到首页启动独立扫描。「智能向导」「磁盘透视」「启动管理」「内存体检」在侧栏「更多工具」里。

| 想做什么 | 操作 | 文件会怎样 |
| --- | --- | --- |
| 清理旧缓存 | 体检后点一行查看用途和路径，再勾选 | 普通缓存永久删除。至少保留最近一天的文件，部分规则保留更久。应用可能重新下载缓存。 |
| 暂时移走不需要的大文件 | 「大文件整理」中选择扫描范围，定位并核对文件后移入回收站或废纸篓 | 清空前仍占用空间。如果系统提示永久删除，请取消并检查回收站设置。 |
| 把文件分门别类放好 | 勾选文件，点「分类移动」，选择存放文件夹 | 在所选位置建立 `DiskButler_整理`，按视频、压缩包等类型分目录。同名文件追加编号，原路径不再保留文件。同盘整理不释放空间。 |
| 把整个文件夹搬到另一块盘 | 「空间搬家」里选择原文件夹和新位置，检查两条完整路径，点「预览搬家」 | 复制并核对文件内容，再切换路径。普通文件夹在原位置留下链接。Windows 部分系统文件夹或应用会更新系统设置或用户环境变量。 |
| 迁回原位置 | 关闭相关程序，在「搬家记录」点「迁回」并确认 | 先在原盘保存并核对新副本，包含搬家后新增和修改的文件。成功切换后移除已核对的搬家副本。 |

## 确认之前

- 清空回收站会永久删除里面的内容，必须单独操作。先到系统回收站还原需要的文件。普通清理不会代替你清空回收站。
- 整理或搬家前，先备份重要资料、退出相关程序，并暂停同步。云端占位文件请先完整下载。确认后不要继续编辑源目录。跨盘移动会逐字节核对内容，耗时取决于磁盘速度。
- 目标位置会自动加上原文件夹名称。请选择另一块固定磁盘上的可写目录，预留至少 100 MB 余量。不要将目标盘拔出或改名。
- 复制阶段取消会保留原文件和已复制的副本。可选择相同位置继续。遇到同名冲突、校验失败、路径异常或记录写入失败，请保留两边文件，按提示核对位置。切换阶段无法撤销正在进行的操作，请等结果出来后再决定是否迁回。
- 迁移不等同于完整备份。跨文件系统时，权限、扩展属性、硬链接关系和稀疏文件的实际占用可能发生变化。系统维护项仅 Windows 提供，位于「垃圾清理 → 系统工具」。

## 构建与验证

使用带 `Zan.Gui`、`Zan.Gui.Markup`、`Zan.Gui.Workplace`、`Zan.Gui.Testing`、`Zan.Gui.Charts`、`Zan.Gui.DataTable`、`Zan.Desktop`、`Zan.Diagnostics` 和 `Zan.Json` 包的 Zan SDK。以下 PowerShell 命令在项目根目录运行，`$sdk` 指向本机 SDK 源码构建目录。

### 生成精简发布包

在已准备好目标平台运行时缓存的 SDK 上运行。脚本使用 `--publish -Oz --strip`，保留运行时安全检查、严格跨线程检查（`--strict-sendable`）与严格空值检查（`--strict-null`）。Windows 使用图形子系统，程序会加载 EXE 内的图标。Linux 链接还需要 WSL Ubuntu，首次构建可先用下方静态构建命令生成运行时缓存。

```powershell
./tools/build-release.ps1 win-x64
./tools/build-release.ps1 linux-x64
./tools/build-release.ps1 macos-arm64
python tools/package-release.py
```

单独构建 Windows 只需要第一条命令，输出为 `build/desktop/win-x64/DiskButler.exe`。最后一条命令需要三个平台都已构建，生成 ZIP、两个 tar.gz 和校验清单。`build` 下还有中间文件和测试截图，无需分发整个目录。

`assets` 整个目录会嵌入程序，只放运行时资源。平台专用图标、原图和 Linux 字体放在 `packaging`，按平台单独分发。

`python tools/render-icon.py` 用 Pillow 生成 1024 像素 PNG、Windows 多尺寸 ICO、macOS ICNS 和程序侧栏用的小图。16 至 32 像素版本简化了细节。主图和 ICNS 不嵌入 Windows 程序。

### 本地验证构建

```powershell
$sdk = 'D:/project/zan-lang'
$zanc = "$sdk/build/zanc.exe"
$common = @('--auto-stdlib', '--pkg-dir', "$sdk/packages", '--embed', 'rules/knowledge.json=rules/knowledge.json', '-O0')
$html = @('--embed', 'src/DiskButler.html=src/DiskButler.html', '--embed', 'assets=assets')
New-Item -ItemType Directory -Force build/local | Out-Null
& $zanc src @common @html --target win-x64 --icon packaging/icons/DiskButler.ico --subsystem windows -o build/local/DiskButler.exe
# 生成本机 SDK 对应的 Linux 运行时缓存，再链接动态加载系统图形库的桌面程序。
& $zanc src @common @html --target linux-x64 -o build/local/DiskButler-static
& $zanc src @common @html --target linux-x64 --emit-obj -o build/local/DiskButler-linux.o
$rt = wsl.exe -d Ubuntu -e wslpath -a "$sdk/build/rt_cache/linux-x64"
wsl.exe -d Ubuntu -e bash tools/link-linux.sh $rt
& $zanc src @common @html --target macos-arm64 -o build/local/DiskButler-macos-arm64
& $zanc tests/SafetyTests.zan src/Engine src/Models src/Platform @common --target win-x64 -o build/local/SafetyTests.exe
& ./build/local/SafetyTests.exe
```

在 macOS 或 Linux 本机可直接运行一键构建与测试脚本（编译主程序并运行 `SafetyTests`、`OptimizeTests`、`PlatformTests`）：

```bash
bash tools/build-posix.sh all   # 编译主程序并运行全部测试（支持 app / test / all）
```

Linux 桌面构建使用 WSL Ubuntu 的 `g++` 和同版本 SDK 的运行时对象。静态产物仅用于准备运行时，无法在本次环境中动态加载 X11。最终程序在 `build/local/linux-x64/`。随包字体为 Noto Sans SC 的常规字重版本，按 SIL OFL 1.1 分发，详见 `packaging/linux/fonts/OFL.txt`。

`SafetyTests` 使用单独的临时文件。要实测跨盘搬家和迁回，请将测试进程的 `LOCALAPPDATA` 或 `XDG_CACHE_HOME` 指向独立的空目录，并将 `DISKBUTLER_TEST_DEST` 设为另一块盘上的测试父目录。`PlatformTests` 包含平台回收站、链接和进程测试。Linux 没有第二块可写固定卷时会明确跳过跨卷往返。旧的 `EngineTests` 会操作系统级配置和进程，只适合隔离的 Windows 测试机。


`tests/OptimizeTests.zan` 用于验证一键优化，可按 `SafetyTests` 的命令替换文件名和输出名编译。测试仅接受尚不存在、以 `diskbutler-optimize-fixture` 结尾的绝对目录。把测试进程的 `DISKBUTLER_EMPTY_TEST_HOME` 和 `LOCALAPPDATA`（Windows）或 `HOME`（Linux / macOS）设为同一个新目录。正常使用无需设置这些变量。

`assets/crush` 中的机器人、碎块、动效帧和音效为本项目原创。可在项目根目录用安装了 Pillow、NumPy 的 Python 执行 `python tools/render-crush.py` 重新生成。
