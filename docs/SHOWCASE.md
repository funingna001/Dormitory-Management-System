# 页面展示

[项目首页](../README.md) · [启动方法](../README.md#快速体验独立-sqlite-演示库) · [报修流程](REPAIR-WORKFLOW.md)

截图均来自实际运行的系统，使用独立的 SQLite 演示库和虚构数据。

- [核心页面](#登录页面)展示登录页和管理员常用功能。
- [多角色工作界面](#多角色工作界面)展示学生、宿管、辅导员和维修人员的工作页面。
- [完整报修流程](#同一张工单的完整报修流程)跟踪一张工单从提交到验收的全过程。
- [其他管理功能页面](#其他管理功能页面)按业务分类展示其余模块。

## 登录页面

使用账号、密码和验证码登录。学生账号由管理员开通。

![登录页面](images/screenshots/core/01-login.png)

## 管理员功能首页

功能按六类业务排列，也可以直接搜索“派单”“调宿”等关键词。

![管理员功能首页](images/screenshots/core/02-admin-home.png)

## 住宿数据概览

查看学生和宿舍数量、男女生人数，以及年级和楼栋分布。

![住宿数据概览](images/screenshots/core/03-overview.png)

## 管理员统计助手

可以查询入住率、剩余房间容量和报修统计。图中未配置 DeepSeek，使用的是本地统计；24 人入住、房间总容量 48 人，入住率为 50%。配置方法见 [统计助手](AI-ASSISTANT.md)。

![统计助手的本地查询结果](images/screenshots/core/04-statistics-assistant.png)

## 学生管理

按学号、姓名、班级等条件查询学生，维护基本资料和住宿安排，支持 Excel 导出。

![学生列表与查询条件](images/screenshots/core/05-students.png)

## 宿舍管理

按楼栋、楼层、房型和入住情况查找房间，查看容量及入住人数。

![宿舍列表](images/screenshots/core/06-dormitories.png)

## 宿舍入住详情

打开房间详情后，可以查看住户，也可以按已建档的学号安排入住。

![房间住户与入住操作](images/screenshots/core/07-residents.png)

## 报修工单

派单状态和维修进度分开显示。列表同时列出负责人、优先级及判断依据，右侧的验收意见和操作需要横向滚动查看。

![报修工单列表](images/screenshots/core/08-work-orders.png)

## 派单窗口

管理员或负责楼栋的宿管指定维修人员，填写处理说明。优先级默认按故障描述判断，也可以手动调整。

![维修人员派单窗口](images/screenshots/core/09-dispatch.png)

## 工单处理记录

从提交报修到验收，每一步都会记录操作人、说明和时间。维修人员提交验收后，由报修人或本宿舍当前宿舍长确认；验收不通过会退回“处理中”。

![已完成工单的处理记录](images/screenshots/core/10-work-order-history.png)

后端实现见 [WorkOrderService.java](../src/main/java/com/example/dormitory/business/WorkOrderService.java)，操作步骤见 [报修流程](REPAIR-WORKFLOW.md)。

## 床位管理

查看各床位的入住、空闲和预留情况，安排入住或调整状态。

![床位列表](images/screenshots/core/11-beds.png)

## 多角色工作界面

不同角色可见的入口、数据范围和操作权限见[角色权限摘要](ROLE-PERMISSIONS.md)。

### 学生：我的宿舍

查看本人的宿舍、床位容量和个人资料；侧栏提供本人的住宿申请、费用账单、报修等入口。

![学生的宿舍与个人资料](images/screenshots/roles/role-student-profile.png)

### 楼栋宿管：负责楼栋的报修工单

查看负责楼栋的报修记录，安排维修人员并跟进处理进度。

![宿管的报修工作界面](images/screenshots/roles/role-manager-repairs.png)

### 辅导员：住宿申请

查看权限范围内学生的入住、调宿和退宿申请，进行相应审批。

![辅导员的住宿申请界面](images/screenshots/roles/role-counselor-applications.png)

### 维修人员：我的维修工单

仅展示已派给当前维修账号的工单。维修人员从这里开始处理、填写完成说明并提交验收。

![维修人员的个人工单界面](images/screenshots/roles/role-worker-repairs.png)

## 同一张工单的完整报修流程

以下截图跟踪同一张工单。自动化脚本分别登录学生、管理员和维修人员的演示账号，后端记录每一步的状态变化。时间戳反映演示操作的先后顺序，无法据此估算实际维修耗时。

### 1. 学生填写并提交报修

学生选择报修类型，填写故障描述；提交后生成工单，等待管理员或宿管派单。

![学生填写报修内容](images/screenshots/repair/flow-01-submit.png)

### 2. 学生查看待派单状态

新工单已经提交，但尚未指定维修人员。“待处理”表示维修进度，“待派单”表示责任分配状态。

![新工单等待派单](images/screenshots/repair/flow-02-waiting.png)

### 3. 管理员指定维修人员

管理员选择维修账号，保留自动优先级或手动调整，并填写处理说明后确认派单。

![管理员为同一工单派单](images/screenshots/repair/flow-03-dispatch.png)

### 4. 维修人员开始处理

被指定的维修人员在自己的工单列表中接到任务，填写说明并开始处理，工单变为“处理中”。维修完成后，再填写完成说明并提交验收。

![维修人员开始处理同一工单](images/screenshots/repair/flow-04-processing.png)

### 5. 学生验收并评价

维修人员提交验收后，报修学生打开验收窗口，填写意见和评分；未通过也可以退回重修。

![学生填写验收意见与评分](images/screenshots/repair/flow-05-review.png)

### 6. 工单完成

学生确认验收通过后，工单状态变为“已完成”，列表保留维修完成说明和验收意见。

![同一工单验收完成](images/screenshots/repair/flow-06-completed.png)

### 7. 查看全过程记录

处理记录串联报修、派单、开始维修、提交验收和验收通过，包含每一步的操作人、说明和时间。

![同一工单从提交到验收的完整记录](images/screenshots/repair/flow-07-history.png)

详细规则见 [报修流程](REPAIR-WORKFLOW.md)。

## 其他管理功能页面

以下为管理员视角的补充页面，按首页的业务分类排列。点击分类展开截图；部分宽表需要横向滚动查看右侧字段。

<details>
<summary>数据与查询：住宿数据核对</summary>

### 住宿数据核对

核对宿舍登记人数、实际入住人数、床位和有效住宿历史，查找关联或数量异常。

![住宿数据核对](images/screenshots/admin/admin-consistency.png)

</details>

<details>
<summary>宿舍与床位：楼栋、房间状态、宿舍长</summary>

### 楼栋管理

维护楼栋名称、性别等基本信息。

![楼栋管理](images/screenshots/admin/admin-buildings.png)

### 房间停用与维修

查看房间状态，办理停用、维修或恢复，并记录原因。

![房间停用与维修](images/screenshots/admin/admin-rooms.png)

### 宿舍长任命与交接

查看宿舍长任命及离任记录，办理任命和交接。

![宿舍长任命与交接](images/screenshots/admin/admin-leaders.png)

</details>

<details>
<summary>学生与入住：档案、住宿申请、历史、新生导入与分配</summary>

### 学籍与住宿档案

管理学院、专业、辅导员和学籍状态，查看住宿信息与账号开通情况。

![学籍与住宿档案](images/screenshots/admin/admin-archives.png)

### 入住 / 调宿 / 退宿

查看申请类型、目标宿舍、办理进度及审批意见，按流程审批和办理。

![入住调宿退宿申请](images/screenshots/admin/admin-applications.png)

### 住宿历史

查看学生历次入住和退宿时间、原因与经办人。

![住宿历史](images/screenshots/admin/admin-history.png)

### 新生导入与批量分配

通过 XLSX 模板导入学生名单，先校验预览再确认；选择未入住学生和楼栋后，也可以预览床位分配。

![新生导入与批量分配](images/screenshots/admin/admin-batch.png)

</details>

<details>
<summary>校园服务：检查、留宿、访客、公告和消息</summary>

### 卫生与安全检查

登记检查评分、问题和整改期限，跟进整改与复查。

![卫生与安全检查](images/screenshots/admin/admin-inspections.png)

### 留宿 / 外宿 / 晚归

查看登记原因、时间和审批进度，记录实际返校情况。

![留宿外宿晚归登记](images/screenshots/admin/admin-stays.png)

### 访客登记

记录访客、被访学生、到访和离开时间。

![访客登记](images/screenshots/admin/admin-visitors.png)

### 通知公告

发布全校或指定楼栋公告，查看公告内容和已读情况。

![通知公告](images/screenshots/admin/admin-announcements.png)

### 消息与待办

查看发送给当前账号的通知和业务待办，标记已读。

![消息与待办](images/screenshots/admin/admin-notifications.png)

</details>

<details>
<summary>费用与物品：费用台账、家具钥匙、领用交接</summary>

### 住宿费用台账

查看住宿及水电等费用账单，登记已核实的缴费或退款流水。这里是人工登记台账，未接入第三方支付。

![住宿费用台账](images/screenshots/admin/admin-bills.png)

### 家具设备与钥匙

维护宿舍资产及钥匙，查看可用、领用和维修等状态。

![家具设备与钥匙](images/screenshots/admin/admin-assets.png)

### 领用与退宿交接

查看学生领用物品及归还记录，登记归还、损坏或丢失情况。

![领用与退宿交接](images/screenshots/admin/admin-handovers.png)

</details>

<details>
<summary>系统与权限：账号、业务规则、操作记录及修改密码</summary>

### 账号与楼栋权限

维护工作人员账号、启用状态和宿管负责的楼栋，设置改密要求。

![账号与楼栋权限](images/screenshots/admin/admin-accounts.png)

### 住宿业务规则

设置退宿前的费用结清、物品交接要求，以及学生报修资格。

![住宿业务规则](images/screenshots/admin/admin-settings.png)

### 业务操作记录

查看操作人、动作、业务对象和记录时间，用于追溯变更。

![业务操作记录](images/screenshots/admin/admin-audit.png)

### 修改密码

用户输入当前密码和新密码进行修改；账号要求首次改密时，会先进入此页面。

![修改密码页面](images/screenshots/admin/admin-password.png)

</details>

## 截图环境

Chrome 桌面浏览器，视口 1600 × 1050。列表截取完整页面，弹窗截取当前视口。

- 2026-11-05 拍摄管理端核心页面，演示库包含 3 栋楼、12 间宿舍、24 名学生和 6 张报修工单。
- 2026-11-12 使用演示库副本补拍各角色的工作界面、管理功能和完整报修流程。
- 2026-12-19 更新「登录页面」「住宿历史」和「宿舍长任命与交接」。管理员（`admin`）和楼栋宿管（`demo_manager`）在示例一号楼各办理了一次换床和一次交接。`SYSTEM` 表示系统自动接入的历史记录。

[演示数据脚本](DEMO.md)只提供少量基础记录。拍摄时另行补充了业务数据和不同状态的工单，首次启动时的数据数量会有所不同。
