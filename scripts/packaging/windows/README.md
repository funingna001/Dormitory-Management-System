# Windows x64 体验包构建

体验者直接下载 [发行版](https://github.com/funingna001/Dormitory-Management-System/releases) 中的 Windows ZIP。以下步骤供维护者在 Windows x64 上打包。

## 构建

准备 x64 JDK 17（含 `jlink`）、Maven 3.9+、Node.js 22.12+ 和 Python 3.11+。先按 [项目首页](../../../README.md#构建与验证) 完成后端验证。在项目根目录用 PowerShell 运行以下命令。

```powershell
python scripts/packaging/windows/build.py
```

脚本读取 `pom.xml` 和 `frontend/package.json` 的版本。以 1.0.0 为例，默认写入 `artifacts/releases/v1.0.0/`。

| 产物 | 用途 |
| --- | --- |
| `Dormitory-System-v1.0.0-Windows.zip` | 包含启动脚本、体验指南、应用和 Java 运行时 |
| `SHA256SUMS.txt` | 记录该次构建的 SHA-256，供下载后核对文件完整性 |

已有同名产物时，使用 `--output artifacts/preview-v1.0.0` 指向新目录。依赖缓存齐全时可加 `--offline`，优先使用项目内的 `.npm-cache` 和 `.maven-repository`。

## 构建范围

- 构建使用当前工作区的文件。在 Git 仓库中，应用源码只取已跟踪且符合清单的文件。打包模板直接从本目录读取。正式发行时请使用已核对的干净提交。
- 脚本在临时目录执行前端测试与构建，将网页放入应用 JAR。只在临时副本中接入 `WindowsDemo.java`，允许匿名读取首页和静态资源，原有业务接口继续鉴权。
- [演示数据脚本](../../create-demo.py) 在临时目录创建虚构数据。包内仅保留示例记录的插入语句。首次启动在解压目录创建 `data/demo.db`，服务仅监听 `127.0.0.1` 的可用端口。
- `launcher-template.txt` 在打包时生成 UTF-8 无 BOM、CRLF 换行的 `启动系统.bat`。请从完整解压的目录启动，保留 `app` 和 `runtime` 的相对位置。

验收与发布步骤见 [发布说明](../../../docs/RELEASING.md)。
