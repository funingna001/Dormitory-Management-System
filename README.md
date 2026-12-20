<h1 align="center">🏫 高校宿舍资源与住宿服务管理系统</h1>
<p align="center"><strong>University Dormitory Resource and Accommodation Service Management System</strong></p>

<p align="center">
  <img alt="Java 17" src="https://img.shields.io/badge/Java-17-E76F00?logo=openjdk&amp;logoColor=white">
  <img alt="Spring Boot 4" src="https://img.shields.io/badge/Spring%20Boot-4-539B36?logo=springboot&amp;logoColor=white">
  <img alt="Spring Security" src="https://img.shields.io/badge/Spring%20Security-438A32?logo=springsecurity&amp;logoColor=white">
  <img alt="Vue 3" src="https://img.shields.io/badge/Vue-3-26855D?logo=vuedotjs&amp;logoColor=white">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-646CFF?logo=vite&amp;logoColor=white">
  <img alt="MySQL 8" src="https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&amp;logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-175477?logo=sqlite&amp;logoColor=white">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-3264A8"></a>
</p>

<p align="center">从分配床位到退宿交接，管理员、楼栋宿管、辅导员、学生和维修人员在同一系统中协作。</p>

<p align="center">
  <a href="https://github.com/funingna001/Dormitory-Management-System/releases">📦 下载 Windows 体验版</a> ·
  <a href="docs/SHOWCASE.md">页面截图</a> ·
  <a href="#design">设计图</a> ·
  <a href="#code">核心代码</a> ·
  <a href="#start">快速启动</a> ·
  <a href="#docs">文档</a>
</p>

[![管理员功能首页，点击查看各角色的系统截图](docs/images/screenshots/core/02-admin-home.png)](docs/SHOWCASE.md)

## ✨ 核心特性

- **权限管理**　宿管按楼栋管理住宿，辅导员审核所带学生的申请，维修人员只看派给自己的工单。
- **住宿管理**　入住和调宿获批后预留床位 3 天，实际办理时再更新床位、宿舍人数和住宿记录。
- **校园服务**　支持报修派单与验收、通知公告、访客登记、留宿申请和卫生检查。
- **费用与物品**　按学生出账或按宿舍分摊，管理员核实后登记缴费与退款。退宿时可检查欠费和未归还物品。
- **批量处理**　支持 Excel 导入预览与导出。批量分配床位时，任一记录冲突则整批回滚。
- **统计助手**　后端统计入住率、楼栋分布和报修情况。DeepSeek 仅识别查询意图，未配置时仍可本地查询。

截图使用虚构数据。系统未接入第三方支付、短信或门禁。

[全部页面截图](docs/SHOWCASE.md) · [一张工单的完整报修流程](docs/SHOWCASE.md#同一张工单的完整报修流程) · [业务规则](docs/BUSINESS-FEATURES.md)

<a name="design"></a>

## 🏗️ 系统设计

[![总体架构图：Vue 3 前端、Spring Boot 后端、数据库与本地图片存储](docs/images/diagrams/architecture.png)](docs/images/diagrams/architecture.png)

<details>
<summary>系统登录与权限分流流程图</summary>

[![会话检查、验证码登录、初始密码修改与五种角色分流](docs/images/diagrams/login-flow.png)](docs/images/diagrams/login-flow.png)

</details>

<details>
<summary>住宿申请与办理流程图</summary>

[![学生提交申请，审核通过后由管理员或负责宿管办理入住、调宿或退宿](docs/images/diagrams/housing-flow.png)](docs/images/diagrams/housing-flow.png)

管理员、负责宿管或辅导员审核申请。预留到期后需重新申请，原床位变更后需先撤销原申请。欠费或物品交接问题解决后可重试。

</details>

<details>
<summary>报修工单处理泳道图</summary>

[![学生报修、管理人员派单、维修人员处理、报修人或本宿舍当前宿舍长验收](docs/images/diagrams/repair-flow.png)](docs/images/diagrams/repair-flow.png)

</details>

<details>
<summary>核心数据库 E-R 图</summary>

[![学生、床位、住宿申请、住宿记录、报修和账单等 11 个核心实体的关系](docs/images/diagrams/er-diagram.png)](docs/images/diagrams/er-diagram.png)

图中标注的是最大关联数量。学生同一时间最多占用一个床位，可以有多条住宿记录。入住和调宿获批时须指定目标床位，退宿无需指定。[查看完整建表脚本](src/main/resources/db/)

</details>

<a name="code"></a>

## 💻 核心代码导航

| 模块与实现要点 | 源码入口 |
| --- | --- |
| **身份认证** · 验证码登录与会话管理 | [AuthController](src/main/java/com/example/dormitory/controller/AuthController.java) |
| **接口安全** · 设置接口权限和 CSRF 防护 | [SecurityConfig](src/main/java/com/example/dormitory/config/SecurityConfig.java) |
| **数据权限** · 限定可访问的楼栋和学生 | [BusinessAccess](src/main/java/com/example/dormitory/business/BusinessAccess.java) |
| **住宿审批** · 审批时预留，办理时入住 | [HousingBusinessService](src/main/java/com/example/dormitory/business/HousingBusinessService.java) |
| **床位变更** · 同一事务内换床并更新住宿记录 | [HousingLedger](src/main/java/com/example/dormitory/business/HousingLedger.java) |
| **并发控制** · 按固定顺序锁定学生及相关房间 | [DomainLocks](src/main/java/com/example/dormitory/business/DomainLocks.java) |
| **报修工单** · 验收未通过时退回原负责人重修 | [WorkOrderService](src/main/java/com/example/dormitory/business/WorkOrderService.java) |
| **批量处理** · 校验导入数据，防止重复确认 | [BatchBusinessService](src/main/java/com/example/dormitory/business/BatchBusinessService.java) |
| **费用与物品** · 校验退款上限和物品归属 | [FinanceAssetService](src/main/java/com/example/dormitory/business/FinanceAssetService.java) |
| **AI 统计** · 固定 SQL 查询与本地回退 | [AiServiceImpl](src/main/java/com/example/dormitory/service/impl/AiServiceImpl.java) |
| **前端权限** · 菜单和页面共用角色白名单 | [permissions.js](frontend/src/permissions.js) |

[前端源码](frontend/src/) · [后端源码](src/main/java/com/example/dormitory/) · [数据库脚本](src/main/resources/db/) · [自动化测试](src/test/java/com/example/dormitory/)

<a name="start"></a>

## 🚀 快速启动

### Windows x64 体验版

从 [GitHub Releases](https://github.com/funingna001/Dormitory-Management-System/releases) 下载以 `-Windows.zip` 结尾的附件，完整解压后双击 **启动系统.bat**。包内自带 Java 和 SQLite。

用 `admin` 和启动窗口显示的密码登录。按包内 `使用说明.html` 切换角色，体验派单、维修和验收。结束时回到启动窗口按回车。

<a name="快速体验独立-sqlite-演示库"></a>

### 从源码运行（SQLite 演示库）

需要 JDK 17、Node.js 22.12+ 和 Maven 3.9+。未安装 Maven 时可用 `bash ./mvnw`（Windows 用 `.\mvnw.cmd`），首次运行会下载 Maven。

无需安装 MySQL。在项目根目录打开 PowerShell。首次启动前可用 Python 3 执行 `python scripts/create-demo.py` 生成[演示数据](docs/DEMO.md)，也可直接启动空库。

**1. 启动后端**（默认端口 `8030`）。初始密码至少 12 个字符，至多 72 个 UTF-8 字节。

```powershell
$password = Read-Host '管理员初始密码' -AsSecureString
$env:ADMIN_INITIAL_PASSWORD = [System.Net.NetworkCredential]::new('', $password).Password
$env:SQLITE_DB_URL = 'jdbc:sqlite:./demo.db?busy_timeout=10000&foreign_keys=on'
powershell -ExecutionPolicy Bypass -File scripts/start-backend.ps1 -Database sqlite
```

Linux / macOS 设置相同的环境变量后执行 `bash ./mvnw spring-boot:run -Dspring-boot.run.profiles=sqlite`。

**2. 启动前端**。在项目根目录另开一个终端。

```sh
cd frontend
npm ci --ignore-scripts
npm run dev
```

**3. 登录** [http://127.0.0.1:5173](http://127.0.0.1:5173)，输入 `admin`、初始密码和验证码。已有管理员账号时，启动脚本不会重置密码。

<details>
<summary>MySQL 8 部署（默认数据库）</summary>

用数据库管理员账号建库并创建应用账号。执行前替换示例密码。

```sql
CREATE DATABASE susheguanli CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'dormitory_app'@'127.0.0.1' IDENTIFIED BY 'replace-with-a-unique-password';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX ON susheguanli.* TO 'dormitory_app'@'127.0.0.1';
```

首次配置时在根目录执行 `Copy-Item .env.example .env`，填写 `DB_USERNAME`、`DB_PASSWORD` 和 `ADMIN_INITIAL_PASSWORD`。已有 `.env` 时直接编辑，勿提交密钥。默认连接 `127.0.0.1:3306/susheguanli`，可通过 `DB_URL` 修改。应用自动建表，无需导入根目录的 `schema.sql`。

在项目根目录打开两个 PowerShell 终端，各执行一条命令。

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start-backend.ps1
powershell -ExecutionPolicy Bypass -File scripts/start-frontend.ps1
```

</details>

<details>
<summary>DeepSeek 配置（可选）</summary>

在根目录 `.env` 中设置 `DEEPSEEK_API_KEY`，重启后端后进入「数据概览 → 管理员统计助手」。默认模型为 `deepseek-flash`，可用 `DEEPSEEK_MODEL` 修改。未配置密钥时仍可使用本地统计。[配置与统计口径](docs/AI-ASSISTANT.md)

</details>

<a name="构建与验证"></a>

<details>
<summary>构建、测试与生产部署</summary>

```sh
mvn verify
cd frontend
npm ci --ignore-scripts
npm test
npm run build
```

后端测试使用独立临时数据库，AI 测试使用本机模拟服务，无需 API Key。[GitHub Actions](.github/workflows/ci.yml) 自动执行后端验证、前端测试与构建。

重点用例见[住宿办理与预留到期](src/test/java/com/example/dormitory/BusinessIntegrationTest.java)、[并发分配](src/test/java/com/example/dormitory/OptimizationIntegrationTest.java)、[角色权限](src/test/java/com/example/dormitory/RoleBoundaryIntegrationTest.java)、[报修验收](src/test/java/com/example/dormitory/RepairWorkflowIntegrationTest.java)和[统计回退](src/test/java/com/example/dormitory/AiQueryIntegrationTest.java)。

生产环境在根目录运行 `java -jar target/dormitory-1.0.0.jar`，部署前端 `frontend/dist/`。参考 [Nginx 配置](deploy/nginx.conf) 统一域名，使用 HTTPS 时设置 `COOKIE_SECURE=true`。

</details>

<a name="docs"></a>

## 📚 项目文档

| 主题 | 文档 |
| --- | --- |
| 系统体验 | [页面截图](docs/SHOWCASE.md) · [演示数据](docs/DEMO.md) · [报修流程](docs/REPAIR-WORKFLOW.md) |
| 业务与接口 | [业务说明](docs/BUSINESS-FEATURES.md) · [接口文档](docs/API.md) · [业务 API](docs/BUSINESS-API.md) |
| 权限与安全 | [角色权限](docs/ROLE-PERMISSIONS.md) · [认证与会话](docs/AUTH-HARDENING.md) · [数据保护](docs/SECURITY.md) |
| 数据与运维 | [统计助手](docs/AI-ASSISTANT.md) · [导出与事务](docs/OPTIMIZATIONS.md) · [备份与恢复](docs/BACKUP-RESTORE.md) |

## 📄 开源协议

[MIT License](LICENSE) · [参与贡献](CONTRIBUTING.md) · [安全反馈](SECURITY.md) · [发布说明](docs/RELEASING.md)
