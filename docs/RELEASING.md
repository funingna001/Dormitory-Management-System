# 发布说明

## 构建

提交前按 [构建与验证](../README.md#构建与验证) 运行后端验证、前端测试和构建。用新演示库检查启动步骤，页面有变化时更新 [截图](SHOWCASE.md)。

## Windows x64 体验版

1. 核对 `pom.xml` 和 `frontend/package.json` 的版本，按 [打包说明](../scripts/packaging/windows/README.md) 生成 ZIP 和 `SHA256SUMS.txt`。
2. 把 ZIP 解压到新的本地目录，按包内指南登录，走完派单、处理、验收流程。按回车停止后重新启动，确认处理记录仍在。
3. 发布前确认标签指向通过验证的提交，检查 GitHub Actions 结果。若构建输入发生变化，重新打包、验收并计算校验值。
4. 只将原始 Windows ZIP 和与它配套的 `SHA256SUMS.txt` 添加到 GitHub Release。运行过的目录含有本机数据，请勿重新压缩分发。

## 确认提交内容

在项目根目录核对工作区和暂存区。

```powershell
git status --short --untracked-files=all
git diff --check
git diff --cached --stat
```

提交源码、打包脚本、文档和演示截图。`.env`、数据库、附件、备份、构建产物、缓存及日志留在本机。`.gitignore` 对已跟踪文件不生效，发布前须单独核对。

`artifacts/`、`artifacts-*.json` 和本机迁移记录 `docs/MYSQL-MIGRATION.md` 也不参与发布。展示页使用相对路径，提交时需包含 `docs/images/` 中的图片。

## 配置与数据

仓库只提供 [.env.example](../.env.example)，初始化密码由部署者设置。截图使用虚构数据，不附带真实学生资料。密钥如果曾经公开，先撤销并更换，再处理仓库记录。

最后核对文档链接和许可证。需要接受私密漏洞反馈时，在 GitHub 仓库设置中开启 Private vulnerability reporting，说明见 [安全反馈](../SECURITY.md)。
