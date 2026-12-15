# 基于Flask+Vue的面向AI Agent探测式负载的区块链

**项目编号** `A-024`  
**技术栈** Flask / Vue

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-024，基于Flask+Vue的面向AI Agent探测式负载的区块链」。具体材料以回复为准。

## 项目简介

本系统是一个面向AI Agent探测式负载的区块链并发控制管理平台，旨在提供AI Agent任务管理、区块链节点管理、并发控制配置、状态同步监控、安全审计等功能。系统结合AI大模型（通义千问）进行智能分析，通过区块链技术确保数据的不可篡改性和可追溯性。

为管理员提供Blockchain、任务、认证、角色、用户、审核等后台管理能力，保证基础数据可维护、业务记录可追溯。

#### 适用角色

- **超级管理员**　拥有系统全部权限，可进行系统配置、角色管理、菜单管理。
- **管理员**　可管理任务、节点、查看审计日志。
- **普通用户**　可查看任务状态、提交任务、查看区块链数据。

#### 核心功能

**系统管理模块**

- **用户管理**　用户的增删改查、状态启用/禁用、密码重置、头像上传。
- **角色管理**　角色的增删改查、为角色分配菜单权限。
- **菜单管理**　菜单的增删改查、菜单树形结构管理、菜单图标设置。
- **系统日志**　操作日志记录与查询。

**AI Agent任务管理模块**

- **任务创建**　创建AI Agent探测任务，设置任务参数、执行策略（顺序/并行）。
- **任务列表**　展示所有任务，支持按状态、类型筛选，分页查询。
- **任务详情**　查看任务执行步骤、每轮交互结果、执行时间线。
- **任务调度**　智能合约动态调度任务，支持任务优先级设置。
- **AI智能分析**　调用通义千问大模型对任务执行结果进行智能分析。

**区块链管理模块**

- **节点管理**　区块链节点的添加、删除、启停、状态监控。
- **区块浏览**　查看区块信息、区块高度、交易详情。
- **智能合约**　智能合约的部署、调用、执行记录。
- **链上数据**　查看链上存储的数据记录。

**并发控制模块**

- **并发策略配置**　配置锁机制类型、事务隔离级别、并发度。
- **并发监控**　实时监控当前并发任务数、锁等待情况、事务冲突。

**安全审计模块**

- **审计日志**　所有操作的审计记录。
- **回滚记录**　任务回滚操作记录。
- **安全告警**　异常操作告警通知。

- **界面采用经典后台三栏结构**　顶部栏（系统名称 + 当前用户 + 退出） + 左侧菜单（按模块折叠） + 右侧内容区（路由视图）。菜单项与路由表一一对应，登录后按角色加载。

- **展示列**　用户名 / 密码 / 昵称 / 头像路径 / 邮箱 / 手机号 / 性别 0未知 1男 2女 / 状态 0禁用 1启用。

- **越权防护**　查询与修改操作均带当前登录用户 ID 作为条件，防止通过改 URL 参数访问他人数据。

**性能优化**

- **分页查询**　列表接口统一使用分页参数（pageNum / pageSize），数据库层 LIMIT，避免全表返回。
- **静态资源**　图片统一存放于 uploads / static 目录，由服务端直接返回，避免重复读写数据库。
- **连接池**　数据库连接由框架连接池统一管理（SQLAlchemy Pool），避免每次请求新建连接。

#### 业务流程与规则

**状态同步与验证模块**

- **状态快照**　查看系统状态快照列表。
- **同步日志**　状态同步操作日志。
- **状态验证**　对链上状态进行验证，确保一致性。

#### 系统设计

**技术栈**

- AI：通义千问大模型（qwen-turbo）。
- **区块链**　自研简易区块链引擎。

请求自上而下穿过各层，返回值再自下而上封装。登录态校验通过装饰器注入到每个接口函数上。

## 界面截图

[![演示视频 00:12](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/01.jpg)
[![演示视频 00:43](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/02.jpg)

[![演示视频 01:01](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/03.jpg)
[![演示视频 02:00](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/04.jpg)

[![项目界面 5](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/05.jpg)
[![项目界面 6](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/06.jpg)

[![项目界面 7](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/07.jpg)
[![项目界面 8](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/08.jpg)

[![项目界面 9](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/09.jpg)
[![项目界面 10](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-024/10.jpg)

图片来自项目原始截图、演示视频截帧。

### 演示视频

原项目包含演示视频。联系时发送「领取项目 A-024」，可一并询问对应视频。

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
