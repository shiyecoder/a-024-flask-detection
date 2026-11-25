-- ============================================
-- 面向AI Agent探测式负载的区块链并发控制系统
-- 数据库初始化脚本
-- ============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS blockchain_agent DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE blockchain_agent;

-- ============================================
-- 1. 用户表
-- ============================================
DROP TABLE IF EXISTS sys_user;
CREATE TABLE sys_user (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
  username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
  password VARCHAR(255) NOT NULL COMMENT '密码',
  nickname VARCHAR(50) COMMENT '昵称',
  avatar VARCHAR(500) COMMENT '头像路径',
  email VARCHAR(100) COMMENT '邮箱',
  phone VARCHAR(20) COMMENT '手机号',
  gender TINYINT DEFAULT 0 COMMENT '性别 0未知 1男 2女',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1启用',
  role_id BIGINT COMMENT '角色ID',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='用户表';

-- ============================================
-- 2. 角色表
-- ============================================
DROP TABLE IF EXISTS sys_role;
CREATE TABLE sys_role (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '角色ID',
  role_name VARCHAR(50) NOT NULL COMMENT '角色名称',
  role_key VARCHAR(50) NOT NULL UNIQUE COMMENT '角色标识',
  description VARCHAR(200) COMMENT '角色描述',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1启用',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='角色表';

-- ============================================
-- 3. 菜单表
-- ============================================
DROP TABLE IF EXISTS sys_menu;
CREATE TABLE sys_menu (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '菜单ID',
  parent_id BIGINT DEFAULT 0 COMMENT '父菜单ID',
  menu_name VARCHAR(50) NOT NULL COMMENT '菜单名称',
  path VARCHAR(200) COMMENT '路由路径',
  component VARCHAR(200) COMMENT '组件路径',
  icon VARCHAR(50) COMMENT '菜单图标',
  sort_order INT DEFAULT 0 COMMENT '排序',
  menu_type TINYINT DEFAULT 1 COMMENT '类型 1目录 2菜单 3按钮',
  visible TINYINT DEFAULT 1 COMMENT '是否显示 0隐藏 1显示',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1启用',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='菜单表';

-- ============================================
-- 4. 角色菜单关联表
-- ============================================
DROP TABLE IF EXISTS sys_role_menu;
CREATE TABLE sys_role_menu (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
  role_id BIGINT NOT NULL COMMENT '角色ID',
  menu_id BIGINT NOT NULL COMMENT '菜单ID',
  UNIQUE KEY uk_role_menu (role_id, menu_id)
) ENGINE=InnoDB COMMENT='角色菜单关联表';

-- ============================================
-- 5. 系统操作日志表
-- ============================================
DROP TABLE IF EXISTS sys_log;
CREATE TABLE sys_log (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
  user_id BIGINT COMMENT '操作用户ID',
  username VARCHAR(50) COMMENT '操作用户名',
  operation VARCHAR(200) COMMENT '操作内容',
  method VARCHAR(200) COMMENT '请求方法',
  params TEXT COMMENT '请求参数',
  ip VARCHAR(50) COMMENT 'IP地址',
  status TINYINT DEFAULT 1 COMMENT '状态 0失败 1成功',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间'
) ENGINE=InnoDB COMMENT='系统操作日志表';

-- ============================================
-- 6. AI Agent任务表
-- ============================================
DROP TABLE IF EXISTS agent_task;
CREATE TABLE agent_task (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
  task_name VARCHAR(200) NOT NULL COMMENT '任务名称',
  task_type VARCHAR(50) COMMENT '任务类型：explore探测/verify验证/sync同步',
  description TEXT COMMENT '任务描述',
  exec_strategy VARCHAR(20) DEFAULT 'sequential' COMMENT '执行策略：sequential顺序/parallel并行',
  priority INT DEFAULT 5 COMMENT '优先级 1-10',
  status VARCHAR(20) DEFAULT 'pending' COMMENT '状态：pending待执行/running执行中/completed已完成/failed失败/rollback已回滚',
  total_steps INT DEFAULT 1 COMMENT '总步骤数',
  current_step INT DEFAULT 0 COMMENT '当前步骤',
  result TEXT COMMENT '执行结果',
  ai_analysis TEXT COMMENT 'AI智能分析结果',
  creator_id BIGINT COMMENT '创建人ID',
  start_time DATETIME COMMENT '开始时间',
  end_time DATETIME COMMENT '结束时间',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='AI Agent任务表';

-- ============================================
-- 7. 任务步骤表
-- ============================================
DROP TABLE IF EXISTS agent_task_step;
CREATE TABLE agent_task_step (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '步骤ID',
  task_id BIGINT NOT NULL COMMENT '任务ID',
  step_order INT NOT NULL COMMENT '步骤序号',
  step_name VARCHAR(200) COMMENT '步骤名称',
  step_type VARCHAR(50) COMMENT '步骤类型：request请求/validate验证/compute计算',
  input_data TEXT COMMENT '输入数据',
  output_data TEXT COMMENT '输出数据',
  status VARCHAR(20) DEFAULT 'pending' COMMENT '状态',
  block_hash VARCHAR(255) COMMENT '关联区块哈希',
  exec_time INT DEFAULT 0 COMMENT '执行耗时(ms)',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='任务步骤表';

-- ============================================
-- 8. 区块链节点表
-- ============================================
DROP TABLE IF EXISTS blockchain_node;
CREATE TABLE blockchain_node (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '节点ID',
  node_name VARCHAR(100) NOT NULL COMMENT '节点名称',
  node_address VARCHAR(200) NOT NULL COMMENT '节点地址',
  node_port INT COMMENT '节点端口',
  node_type VARCHAR(20) DEFAULT 'full' COMMENT '节点类型：full全节点/light轻节点/validator验证节点',
  status VARCHAR(20) DEFAULT 'active' COMMENT '状态：active活跃/inactive不活跃/syncing同步中',
  block_height BIGINT DEFAULT 0 COMMENT '当前区块高度',
  connected_peers INT DEFAULT 0 COMMENT '连接节点数',
  cpu_usage DECIMAL(5,2) DEFAULT 0 COMMENT 'CPU使用率',
  memory_usage DECIMAL(5,2) DEFAULT 0 COMMENT '内存使用率',
  last_heartbeat DATETIME COMMENT '最后心跳时间',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='区块链节点表';

-- ============================================
-- 9. 区块信息表
-- ============================================
DROP TABLE IF EXISTS block_info;
CREATE TABLE block_info (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '区块ID',
  block_height BIGINT NOT NULL COMMENT '区块高度',
  block_hash VARCHAR(255) NOT NULL COMMENT '区块哈希',
  prev_hash VARCHAR(255) COMMENT '上一区块哈希',
  timestamp DATETIME COMMENT '时间戳',
  transaction_count INT DEFAULT 0 COMMENT '交易数量',
  block_size INT DEFAULT 0 COMMENT '区块大小(bytes)',
  miner_node VARCHAR(100) COMMENT '出块节点',
  nonce BIGINT DEFAULT 0 COMMENT '随机数',
  merkle_root VARCHAR(255) COMMENT 'Merkle树根',
  status VARCHAR(20) DEFAULT 'confirmed' COMMENT '状态：confirmed确认/pending待确认',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB COMMENT='区块信息表';

-- ============================================
-- 10. 交易记录表
-- ============================================
DROP TABLE IF EXISTS transaction_record;
CREATE TABLE transaction_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '交易ID',
  tx_hash VARCHAR(255) NOT NULL COMMENT '交易哈希',
  block_id BIGINT COMMENT '所属区块ID',
  from_address VARCHAR(255) COMMENT '发送地址',
  to_address VARCHAR(255) COMMENT '接收地址',
  tx_type VARCHAR(50) COMMENT '交易类型：transfer/contract_deploy/contract_call/state_update',
  data TEXT COMMENT '交易数据',
  gas_used INT DEFAULT 0 COMMENT 'Gas消耗',
  status VARCHAR(20) DEFAULT 'success' COMMENT '状态：success成功/failed失败/pending待确认',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB COMMENT='交易记录表';

-- ============================================
-- 11. 智能合约表
-- ============================================
DROP TABLE IF EXISTS smart_contract;
CREATE TABLE smart_contract (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '合约ID',
  contract_name VARCHAR(100) NOT NULL COMMENT '合约名称',
  contract_address VARCHAR(255) COMMENT '合约地址',
  contract_code TEXT COMMENT '合约代码',
  abi_json TEXT COMMENT 'ABI定义',
  description TEXT COMMENT '合约描述',
  version VARCHAR(20) DEFAULT '1.0' COMMENT '版本号',
  status VARCHAR(20) DEFAULT 'active' COMMENT '状态：active活跃/inactive停用',
  deployer VARCHAR(100) COMMENT '部署者',
  deploy_tx_hash VARCHAR(255) COMMENT '部署交易哈希',
  deploy_time DATETIME COMMENT '部署时间',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='智能合约表';

-- ============================================
-- 12. 并发控制策略表
-- ============================================
DROP TABLE IF EXISTS concurrency_strategy;
CREATE TABLE concurrency_strategy (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
  strategy_name VARCHAR(100) NOT NULL COMMENT '策略名称',
  lock_type VARCHAR(50) DEFAULT 'optimistic' COMMENT '锁类型：optimistic乐观锁/pessimistic悲观锁/hybrid混合',
  isolation_level VARCHAR(50) DEFAULT 'READ_COMMITTED' COMMENT '隔离级别',
  max_concurrency INT DEFAULT 100 COMMENT '最大并发数',
  timeout INT DEFAULT 30000 COMMENT '超时时间(ms)',
  retry_count INT DEFAULT 3 COMMENT '重试次数',
  description TEXT COMMENT '策略描述',
  is_default TINYINT DEFAULT 0 COMMENT '是否默认 0否 1是',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1启用',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB COMMENT='并发控制策略表';

-- ============================================
-- 13. 并发监控记录表
-- ============================================
DROP TABLE IF EXISTS concurrency_monitor;
CREATE TABLE concurrency_monitor (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
  active_tasks INT DEFAULT 0 COMMENT '活跃任务数',
  waiting_locks INT DEFAULT 0 COMMENT '等待锁数',
  conflict_count INT DEFAULT 0 COMMENT '冲突次数',
  tps DECIMAL(10,2) DEFAULT 0 COMMENT '每秒交易数',
  avg_latency INT DEFAULT 0 COMMENT '平均延迟(ms)',
  throughput DECIMAL(10,2) DEFAULT 0 COMMENT '吞吐量',
  cpu_usage DECIMAL(5,2) DEFAULT 0 COMMENT 'CPU使用率',
  memory_usage DECIMAL(5,2) DEFAULT 0 COMMENT '内存使用率'
) ENGINE=InnoDB COMMENT='并发监控记录表';

-- ============================================
-- 14. 状态快照表
-- ============================================
DROP TABLE IF EXISTS state_snapshot;
CREATE TABLE state_snapshot (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '快照ID',
  snapshot_name VARCHAR(100) COMMENT '快照名称',
  block_height BIGINT COMMENT '关联区块高度',
  state_hash VARCHAR(255) COMMENT '状态哈希',
  state_data LONGTEXT COMMENT '状态数据JSON',
  snapshot_type VARCHAR(20) DEFAULT 'auto' COMMENT '类型：auto自动/manual手动',
  is_verified TINYINT DEFAULT 0 COMMENT '是否已验证',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB COMMENT='状态快照表';

-- ============================================
-- 15. 安全审计日志表
-- ============================================
DROP TABLE IF EXISTS audit_log;
CREATE TABLE audit_log (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '审计ID',
  event_type VARCHAR(50) COMMENT '事件类型：task_create/task_execute/block_create/contract_deploy/rollback/login',
  event_desc VARCHAR(500) COMMENT '事件描述',
  operator VARCHAR(100) COMMENT '操作人',
  target_type VARCHAR(50) COMMENT '目标类型',
  target_id VARCHAR(100) COMMENT '目标ID',
  before_data TEXT COMMENT '变更前数据',
  after_data TEXT COMMENT '变更后数据',
  ip_address VARCHAR(50) COMMENT 'IP地址',
  risk_level VARCHAR(20) DEFAULT 'low' COMMENT '风险等级：low低/medium中/high高',
  status VARCHAR(20) DEFAULT 'normal' COMMENT '状态：normal正常/warning警告/danger危险',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间'
) ENGINE=InnoDB COMMENT='安全审计日志表';

-- ============================================
-- 16. 回滚记录表
-- ============================================
DROP TABLE IF EXISTS rollback_record;
CREATE TABLE rollback_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '回滚ID',
  task_id BIGINT COMMENT '关联任务ID',
  rollback_reason TEXT COMMENT '回滚原因',
  rollback_step INT COMMENT '回滚到的步骤',
  before_state TEXT COMMENT '回滚前状态',
  after_state TEXT COMMENT '回滚后状态',
  operator VARCHAR(100) COMMENT '操作人',
  status VARCHAR(20) DEFAULT 'success' COMMENT '状态：success成功/failed失败',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间'
) ENGINE=InnoDB COMMENT='回滚记录表';

-- ============================================
-- 17. 安全告警表
-- ============================================
DROP TABLE IF EXISTS security_alert;
CREATE TABLE security_alert (
  id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '告警ID',
  alert_type VARCHAR(50) COMMENT '告警类型：intrusion入侵/anomaly异常/conflict冲突/timeout超时',
  alert_level VARCHAR(20) DEFAULT 'warning' COMMENT '告警等级：info信息/warning警告/critical严重',
  title VARCHAR(200) COMMENT '告警标题',
  content TEXT COMMENT '告警内容',
  source VARCHAR(100) COMMENT '告警来源',
  is_handled TINYINT DEFAULT 0 COMMENT '是否已处理',
  handler VARCHAR(50) COMMENT '处理人',
  handle_time DATETIME COMMENT '处理时间',
  handle_result TEXT COMMENT '处理结果',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '告警时间'
) ENGINE=InnoDB COMMENT='安全告警表';

-- ============================================
-- 插入测试数据
-- ============================================

-- 角色数据
INSERT INTO sys_role (role_name, role_key, description, status) VALUES
('超级管理员', 'super_admin', '拥有系统全部权限', 1),
('管理员', 'admin', '可管理任务、节点、查看审计日志', 1),
('普通用户', 'user', '可查看任务状态、提交任务', 1);

-- 用户数据 (密码均为 123456 的MD5: e10adc3949ba59abbe56e057f20f883e)
INSERT INTO sys_user (username, password, nickname, email, phone, gender, status, role_id) VALUES
('admin', 'e10adc3949ba59abbe56e057f20f883e', '系统管理员', 'admin@example.com', '13800138000', 1, 1, 1),
('zhangsan', 'e10adc3949ba59abbe56e057f20f883e', '张三', 'zhangsan@example.com', '13800138001', 1, 1, 2),
('lisi', 'e10adc3949ba59abbe56e057f20f883e', '李四', 'lisi@example.com', '13800138002', 2, 1, 2),
('wangwu', 'e10adc3949ba59abbe56e057f20f883e', '王五', 'wangwu@example.com', '13800138003', 1, 1, 3),
('zhaoliu', 'e10adc3949ba59abbe56e057f20f883e', '赵六', 'zhaoliu@example.com', '13800138004', 2, 1, 3),
('sunqi', 'e10adc3949ba59abbe56e057f20f883e', '孙七', 'sunqi@example.com', '13800138005', 1, 1, 3),
('zhouba', 'e10adc3949ba59abbe56e057f20f883e', '周八', 'zhouba@example.com', '13800138006', 1, 0, 3),
('wujiu', 'e10adc3949ba59abbe56e057f20f883e', '吴九', 'wujiu@example.com', '13800138007', 2, 1, 3);

-- 菜单数据
INSERT INTO sys_menu (id, parent_id, menu_name, path, component, icon, sort_order, menu_type, visible, status) VALUES
(1, 0, '系统管理', '/system', NULL, 'Setting', 1, 1, 1, 1),
(2, 1, '用户管理', '/system/user', 'system/User', 'User', 1, 2, 1, 1),
(3, 1, '角色管理', '/system/role', 'system/Role', 'UserFilled', 2, 2, 1, 1),
(4, 1, '菜单管理', '/system/menu', 'system/Menu', 'Menu', 3, 2, 1, 1),
(5, 1, '系统日志', '/system/log', 'system/Log', 'Document', 4, 2, 1, 1),
(10, 0, 'AI Agent任务', '/agent', NULL, 'Cpu', 2, 1, 1, 1),
(11, 10, '任务管理', '/agent/task', 'agent/Task', 'List', 1, 2, 1, 1),
(12, 10, '任务调度', '/agent/schedule', 'agent/Schedule', 'Timer', 2, 2, 1, 1),
(13, 10, 'AI智能分析', '/agent/analysis', 'agent/Analysis', 'DataAnalysis', 3, 2, 1, 1),
(20, 0, '区块链管理', '/blockchain', NULL, 'Connection', 3, 1, 1, 1),
(21, 20, '节点管理', '/blockchain/node', 'blockchain/Node', 'Monitor', 1, 2, 1, 1),
(22, 20, '区块浏览', '/blockchain/block', 'blockchain/Block', 'Grid', 2, 2, 1, 1),
(23, 20, '智能合约', '/blockchain/contract', 'blockchain/Contract', 'DocumentCopy', 3, 2, 1, 1),
(24, 20, '交易记录', '/blockchain/transaction', 'blockchain/Transaction', 'Tickets', 4, 2, 1, 1),
(30, 0, '并发控制', '/concurrency', NULL, 'Operation', 4, 1, 1, 1),
(31, 30, '策略配置', '/concurrency/strategy', 'concurrency/Strategy', 'SetUp', 1, 2, 1, 1),
(32, 30, '并发监控', '/concurrency/monitor', 'concurrency/Monitor', 'Odometer', 2, 2, 1, 1),
(40, 0, '状态同步', '/state', NULL, 'Refresh', 5, 1, 1, 1),
(41, 40, '状态快照', '/state/snapshot', 'state/Snapshot', 'Camera', 1, 2, 1, 1),
(42, 40, '状态验证', '/state/verify', 'state/Verify', 'CircleCheck', 2, 2, 1, 1),
(50, 0, '安全审计', '/audit', NULL, 'Shield', 6, 1, 1, 1),
(51, 50, '审计日志', '/audit/log', 'audit/AuditLog', 'Notebook', 1, 2, 1, 1),
(52, 50, '回滚记录', '/audit/rollback', 'audit/Rollback', 'RefreshLeft', 2, 2, 1, 1),
(53, 50, '安全告警', '/audit/alert', 'audit/Alert', 'Bell', 3, 2, 1, 1);

-- 角色菜单关联（超级管理员拥有所有菜单）
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT 1, id FROM sys_menu;

-- 管理员角色菜单
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(2, 1), (2, 2), (2, 5),
(2, 10), (2, 11), (2, 12), (2, 13),
(2, 20), (2, 21), (2, 22), (2, 23), (2, 24),
(2, 30), (2, 31), (2, 32),
(2, 40), (2, 41), (2, 42),
(2, 50), (2, 51), (2, 52), (2, 53);

-- 普通用户菜单
INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(3, 10), (3, 11), (3, 13),
(3, 20), (3, 22), (3, 24),
(3, 30), (3, 32),
(3, 40), (3, 41), (3, 42);

-- AI Agent任务测试数据
INSERT INTO agent_task (task_name, task_type, description, exec_strategy, priority, status, total_steps, current_step, result, creator_id, start_time, end_time, create_time) VALUES
('智能建筑能耗探测任务', 'explore', '对智能建筑系统进行多轮能耗数据探测，分析各楼层用电情况', 'sequential', 8, 'completed', 5, 5, '探测完成：A栋总能耗2340kWh，节能率提升12%', 1, '2026-02-01 09:00:00', '2026-02-01 09:45:30', '2026-01-30 10:00:00'),
('供应链数据验证任务', 'verify', '验证绿色供应链中各环节数据的一致性和可追溯性', 'parallel', 7, 'completed', 4, 4, '验证通过：所有环节数据一致，溯源链路完整', 2, '2026-02-02 14:00:00', '2026-02-02 14:30:00', '2026-02-01 16:00:00'),
('交通流量实时分析', 'explore', '对城市主要路口交通流量进行实时探测和预测分析', 'sequential', 9, 'running', 6, 3, NULL, 1, '2026-02-28 08:00:00', NULL, '2026-02-27 17:00:00'),
('粮食供需匹配探测', 'explore', '多地区粮食供需数据采集与匹配分析', 'parallel', 6, 'completed', 3, 3, '匹配完成：华东地区供需差额-5.2万吨，建议调配', 3, '2026-02-15 10:00:00', '2026-02-15 11:20:00', '2026-02-14 09:00:00'),
('建设项目延误风险评估', 'verify', '基于区块链记录评估在建项目的延误风险', 'sequential', 7, 'completed', 5, 5, '评估完成：3个项目存在中度延误风险', 2, '2026-02-10 09:00:00', '2026-02-10 10:30:00', '2026-02-09 15:00:00'),
('跨链资产同步验证', 'sync', '验证跨链资产转移的状态一致性', 'sequential', 10, 'failed', 4, 2, '同步失败：目标链节点响应超时', 1, '2026-02-20 16:00:00', '2026-02-20 16:15:00', '2026-02-20 15:00:00'),
('多Agent协同决策测试', 'explore', '测试多个AI Agent在区块链上协同决策的性能', 'parallel', 8, 'pending', 8, 0, NULL, 4, NULL, NULL, '2026-02-25 10:00:00'),
('智能合约漏洞检测', 'verify', '对已部署智能合约进行安全漏洞自动检测', 'sequential', 9, 'completed', 3, 3, '检测完成：发现2个中危漏洞，已生成修复建议', 1, '2026-02-18 13:00:00', '2026-02-18 14:00:00', '2026-02-17 11:00:00'),
('分布式存储性能探测', 'explore', '对区块链网络的分布式存储性能进行全面探测', 'parallel', 5, 'rollback', 6, 4, '因节点故障已回滚至第2步', 2, '2026-02-22 09:00:00', '2026-02-22 09:45:00', '2026-02-21 16:00:00'),
('共识算法性能对比', 'explore', 'PoW、PoS、PBFT共识算法在多轮交互场景下的性能对比测试', 'sequential', 7, 'completed', 4, 4, 'PBFT在多轮交互场景下TPS最优，达到1200TPS', 1, '2026-02-12 10:00:00', '2026-02-12 12:00:00', '2026-02-11 14:00:00'),
('数据隐私合规检测', 'verify', '检测链上数据存储是否符合隐私保护规范', 'sequential', 8, 'pending', 5, 0, NULL, 3, NULL, NULL, '2026-02-28 09:00:00'),
('网络延迟优化探测', 'explore', '探测区块链节点间的网络延迟瓶颈并优化', 'parallel', 6, 'running', 4, 1, NULL, 2, '2026-03-01 08:00:00', NULL, '2026-02-28 17:00:00');

-- 任务步骤测试数据
INSERT INTO agent_task_step (task_id, step_order, step_name, step_type, input_data, output_data, status, block_hash, exec_time) VALUES
(1, 1, '初始化探测环境', 'request', '{"target":"building_A","floors":[1,2,3,4,5]}', '{"status":"initialized","sensors":25}', 'completed', '0x1a2b3c4d5e6f', 3200),
(1, 2, '采集各楼层能耗', 'request', '{"type":"energy","period":"2026-01"}', '{"data":[{"floor":1,"kwh":450},{"floor":2,"kwh":520}]}', 'completed', '0x2b3c4d5e6f7a', 8500),
(1, 3, '数据一致性校验', 'validate', '{"check":"consistency"}', '{"result":"passed","confidence":0.98}', 'completed', '0x3c4d5e6f7a8b', 2100),
(1, 4, '能耗趋势分析', 'compute', '{"method":"regression"}', '{"trend":"increasing","rate":0.03}', 'completed', '0x4d5e6f7a8b9c', 5600),
(1, 5, '生成优化建议', 'compute', '{"input":"analysis_result"}', '{"suggestions":["调整空调时段","更换LED灯具"]}', 'completed', '0x5e6f7a8b9c0d', 4300),
(3, 1, '连接交通感知设备', 'request', '{"intersections":["A1","A2","A3","B1","B2"]}', '{"connected":5,"status":"ok"}', 'completed', '0x6f7a8b9c0d1e', 2800),
(3, 2, '实时流量数据采集', 'request', '{"duration":"30min","interval":"5s"}', '{"records":360,"avg_flow":1250}', 'completed', '0x7a8b9c0d1e2f', 12000),
(3, 3, '流量模式识别', 'compute', '{"model":"random_forest"}', NULL, 'running', NULL, 0),
(3, 4, '拥堵预测', 'compute', '{"horizon":"2h"}', NULL, 'pending', NULL, 0),
(3, 5, '信号灯优化建议', 'compute', '{"optimize":"green_wave"}', NULL, 'pending', NULL, 0),
(3, 6, '结果上链存证', 'validate', '{"store":"blockchain"}', NULL, 'pending', NULL, 0);

-- 区块链节点测试数据
INSERT INTO blockchain_node (node_name, node_address, node_port, node_type, status, block_height, connected_peers, cpu_usage, memory_usage, last_heartbeat) VALUES
('主节点-北京', '192.168.1.101', 30303, 'validator', 'active', 152847, 12, 45.20, 62.30, '2026-03-01 12:00:00'),
('全节点-上海', '192.168.1.102', 30303, 'full', 'active', 152847, 10, 32.10, 55.40, '2026-03-01 12:00:00'),
('全节点-广州', '192.168.1.103', 30303, 'full', 'active', 152845, 8, 28.50, 48.70, '2026-03-01 11:59:00'),
('验证节点-深圳', '192.168.1.104', 30303, 'validator', 'active', 152847, 11, 52.30, 68.10, '2026-03-01 12:00:00'),
('轻节点-成都', '192.168.1.105', 30303, 'light', 'active', 152840, 5, 15.80, 32.60, '2026-03-01 11:58:00'),
('全节点-杭州', '192.168.1.106', 30303, 'full', 'syncing', 152800, 7, 78.90, 82.30, '2026-03-01 11:55:00'),
('验证节点-武汉', '192.168.1.107', 30303, 'validator', 'inactive', 152750, 0, 0, 0, '2026-02-28 20:00:00'),
('轻节点-南京', '192.168.1.108', 30303, 'light', 'active', 152842, 4, 12.40, 28.90, '2026-03-01 11:59:00'),
('全节点-西安', '192.168.1.109', 30303, 'full', 'active', 152846, 9, 38.60, 56.20, '2026-03-01 12:00:00'),
('轻节点-重庆', '192.168.1.110', 30303, 'light', 'active', 152838, 3, 10.20, 25.40, '2026-03-01 11:57:00');

-- 区块信息测试数据
INSERT INTO block_info (block_height, block_hash, prev_hash, timestamp, transaction_count, block_size, miner_node, nonce, merkle_root, status) VALUES
(152843, '0xa1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0', '0x90a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9', '2026-03-01 11:50:00', 15, 4096, '主节点-北京', 982347, '0xm1e2r3k4l5e6r7o8o9t0', 'confirmed'),
(152844, '0xb2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1', '0xa1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0', '2026-03-01 11:52:00', 22, 6144, '验证节点-深圳', 128456, '0xm2e3r4k5l6e7r8o9o0t1', 'confirmed'),
(152845, '0xc3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2', '0xb2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1', '2026-03-01 11:54:00', 8, 2048, '主节点-北京', 456789, '0xm3e4r5k6l7e8r9o0o1t2', 'confirmed'),
(152846, '0xd4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3', '0xc3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2', '2026-03-01 11:56:00', 18, 5120, '验证节点-深圳', 789012, '0xm4e5r6k7l8e9r0o1o2t3', 'confirmed'),
(152847, '0xe5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4', '0xd4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3', '2026-03-01 11:58:00', 12, 3584, '主节点-北京', 345678, '0xm5e6r7k8l9e0r1o2o3t4', 'confirmed'),
(152848, '0xf6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5', '0xe5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4', '2026-03-01 12:00:00', 5, 1536, '主节点-北京', 567890, '0xm6e7r8k9l0e1r2o3o4t5', 'pending'),
(152840, '0x70a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9', '0x609a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a', '2026-03-01 11:44:00', 30, 8192, '验证节点-深圳', 234567, '0xm7e8r9k0l1e2r3o4o5t6', 'confirmed'),
(152841, '0x80b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a900', '0x70a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9', '2026-03-01 11:46:00', 14, 3840, '主节点-北京', 890123, '0xm8e9r0k1l2e3r4o5o6t7', 'confirmed'),
(152842, '0x90c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b001', '0x80b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a900', '2026-03-01 11:48:00', 20, 5632, '验证节点-深圳', 456012, '0xm9e0r1k2l3e4r5o6o7t8', 'confirmed'),
(152839, '0x609a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a', '0x508a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a', '2026-03-01 11:42:00', 25, 7168, '主节点-北京', 678901, '0xm0e1r2k3l4e5r6o7o8t9', 'confirmed');

-- 交易记录测试数据
INSERT INTO transaction_record (tx_hash, block_id, from_address, to_address, tx_type, data, gas_used, status, create_time) VALUES
('0xtx001a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d', 1, '0xaddr001', '0xaddr002', 'state_update', '{"task_id":1,"step":1,"state":"completed"}', 21000, 'success', '2026-03-01 11:50:01'),
('0xtx002b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e', 1, '0xaddr001', '0xcontract001', 'contract_call', '{"method":"updateTaskState","args":[1,"running"]}', 35000, 'success', '2026-03-01 11:50:05'),
('0xtx003c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f', 2, '0xaddr002', '0xaddr003', 'transfer', '{"amount":100,"token":"AGT"}', 21000, 'success', '2026-03-01 11:52:01'),
('0xtx004d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a', 2, '0xaddr001', '0xcontract002', 'contract_deploy', '{"name":"TaskScheduler","version":"2.0"}', 150000, 'success', '2026-03-01 11:52:10'),
('0xtx005e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b', 3, '0xaddr003', '0xaddr004', 'state_update', '{"task_id":3,"step":2,"state":"completed"}', 28000, 'success', '2026-03-01 11:54:01'),
('0xtx006f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c', 4, '0xaddr002', '0xcontract001', 'contract_call', '{"method":"verifyState","args":["0xstate_hash"]}', 42000, 'success', '2026-03-01 11:56:03'),
('0xtx007a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d', 4, '0xaddr004', '0xaddr005', 'transfer', '{"amount":50,"token":"AGT"}', 21000, 'failed', '2026-03-01 11:56:08'),
('0xtx008b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e', 5, '0xaddr001', '0xcontract003', 'contract_deploy', '{"name":"ConcurrencyLock","version":"1.0"}', 180000, 'success', '2026-03-01 11:58:01'),
('0xtx009c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f', 5, '0xaddr003', '0xcontract001', 'contract_call', '{"method":"rollback","args":[9,2]}', 55000, 'success', '2026-03-01 11:58:05'),
('0xtx010d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a', 6, '0xaddr002', '0xaddr001', 'state_update', '{"task_id":12,"step":1,"state":"running"}', 25000, 'pending', '2026-03-01 12:00:01'),
('0xtx011abcdef1234567890abcdef12345678', 7, '0xaddr001', '0xcontract002', 'contract_call', '{"method":"scheduleTask","args":[7]}', 38000, 'success', '2026-03-01 11:44:05'),
('0xtx012bcdef1234567890abcdef123456789a', 8, '0xaddr005', '0xaddr001', 'transfer', '{"amount":200,"token":"AGT"}', 21000, 'success', '2026-03-01 11:46:02');

-- 智能合约测试数据
INSERT INTO smart_contract (contract_name, contract_address, contract_code, abi_json, description, version, status, deployer, deploy_tx_hash, deploy_time) VALUES
('TaskScheduler', '0xcontract001', 'contract TaskScheduler { mapping(uint => Task) tasks; function scheduleTask(uint id) public { ... } function updateTaskState(uint id, string state) public { ... } }', '[{"name":"scheduleTask","inputs":[{"name":"id","type":"uint256"}]},{"name":"updateTaskState","inputs":[{"name":"id","type":"uint256"},{"name":"state","type":"string"}]}]', 'AI Agent任务调度智能合约，支持任务的创建、调度和状态更新', '2.0', 'active', 'admin', '0xtx004d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a', '2026-02-01 10:00:00'),
('ConcurrencyLock', '0xcontract002', 'contract ConcurrencyLock { mapping(bytes32 => Lock) locks; function acquireLock(bytes32 id) public { ... } function releaseLock(bytes32 id) public { ... } }', '[{"name":"acquireLock","inputs":[{"name":"id","type":"bytes32"}]},{"name":"releaseLock","inputs":[{"name":"id","type":"bytes32"}]}]', '并发控制锁合约，支持乐观锁和悲观锁机制', '1.0', 'active', 'admin', '0xtx008b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e', '2026-02-15 14:00:00'),
('StateSync', '0xcontract003', 'contract StateSync { mapping(uint => StateSnapshot) snapshots; function createSnapshot(uint height) public { ... } function verifyState(bytes32 hash) public returns (bool) { ... } }', '[{"name":"createSnapshot","inputs":[{"name":"height","type":"uint256"}]},{"name":"verifyState","inputs":[{"name":"hash","type":"bytes32"}],"outputs":[{"type":"bool"}]}]', '状态同步与验证合约，支持增量状态同步和哈希验证', '1.5', 'active', 'zhangsan', NULL, '2026-02-20 09:00:00'),
('AuditTrail', '0xcontract004', 'contract AuditTrail { event AuditEvent(address indexed user, string action, uint timestamp); function logAudit(string action) public { ... } }', '[{"name":"logAudit","inputs":[{"name":"action","type":"string"}]},{"name":"AuditEvent","type":"event"}]', '安全审计追踪合约，记录所有关键操作的不可篡改日志', '1.0', 'active', 'admin', NULL, '2026-01-20 16:00:00'),
('RollbackManager', '0xcontract005', 'contract RollbackManager { function rollback(uint taskId, uint toStep) public { ... } function getCheckpoint(uint taskId) public view returns (uint) { ... } }', '[{"name":"rollback","inputs":[{"name":"taskId","type":"uint256"},{"name":"toStep","type":"uint256"}]},{"name":"getCheckpoint","inputs":[{"name":"taskId","type":"uint256"}]}]', '回滚管理合约，支持任务执行失败后的自动回滚', '1.2', 'active', 'lisi', NULL, '2026-02-10 11:00:00'),
('TokenReward', '0xcontract006', 'contract TokenReward { mapping(address => uint) balances; function reward(address to, uint amount) public { ... } }', '[{"name":"reward","inputs":[{"name":"to","type":"address"},{"name":"amount","type":"uint256"}]}]', '代币奖励合约，用于激励节点参与共识', '1.0', 'inactive', 'admin', NULL, '2026-01-15 10:00:00');

-- 并发策略测试数据
INSERT INTO concurrency_strategy (strategy_name, lock_type, isolation_level, max_concurrency, timeout, retry_count, description, is_default, status) VALUES
('默认乐观锁策略', 'optimistic', 'READ_COMMITTED', 100, 30000, 3, '适用于读多写少的场景，使用版本号控制并发', 1, 1),
('高并发悲观锁策略', 'pessimistic', 'SERIALIZABLE', 50, 60000, 5, '适用于写操作频繁的场景，使用排他锁确保一致性', 0, 1),
('混合锁策略', 'hybrid', 'REPEATABLE_READ', 200, 45000, 4, '读操作使用乐观锁，写操作使用悲观锁，兼顾性能和一致性', 0, 1),
('轻量级探测策略', 'optimistic', 'READ_UNCOMMITTED', 500, 15000, 2, '适用于AI Agent探测任务，允许脏读以提高性能', 0, 1),
('严格一致性策略', 'pessimistic', 'SERIALIZABLE', 20, 120000, 10, '适用于金融级别的严格一致性要求场景', 0, 0);

-- 并发监控数据
INSERT INTO concurrency_monitor (timestamp, active_tasks, waiting_locks, conflict_count, tps, avg_latency, throughput, cpu_usage, memory_usage) VALUES
('2026-03-01 08:00:00', 12, 2, 0, 125.50, 85, 1024.30, 35.20, 48.50),
('2026-03-01 09:00:00', 28, 5, 2, 280.30, 120, 2048.60, 52.40, 62.30),
('2026-03-01 10:00:00', 45, 8, 5, 420.80, 180, 3584.20, 68.70, 75.60),
('2026-03-01 11:00:00', 38, 6, 3, 350.20, 150, 2816.40, 58.30, 68.90),
('2026-03-01 12:00:00', 52, 12, 8, 480.60, 220, 4096.80, 78.50, 82.10),
('2026-03-01 13:00:00', 35, 4, 1, 320.40, 130, 2560.50, 48.60, 58.20),
('2026-03-01 14:00:00', 22, 3, 0, 200.10, 95, 1536.70, 38.90, 52.40),
('2026-03-01 15:00:00', 60, 15, 12, 550.90, 280, 4608.30, 85.20, 88.70),
('2026-03-01 16:00:00', 48, 10, 6, 430.50, 195, 3840.60, 72.10, 78.30),
('2026-03-01 17:00:00', 18, 2, 0, 150.20, 75, 1280.40, 28.40, 42.60),
('2026-03-01 18:00:00', 8, 0, 0, 80.30, 55, 640.20, 18.50, 35.80),
('2026-03-01 19:00:00', 5, 0, 0, 45.60, 40, 384.10, 12.30, 28.90);

-- 状态快照测试数据
INSERT INTO state_snapshot (snapshot_name, block_height, state_hash, state_data, snapshot_type, is_verified, create_time) VALUES
('快照-152840', 152840, '0xstate_hash_840', '{"total_tasks":120,"active_nodes":8,"pending_tx":15}', 'auto', 1, '2026-03-01 11:44:00'),
('快照-152843', 152843, '0xstate_hash_843', '{"total_tasks":122,"active_nodes":9,"pending_tx":8}', 'auto', 1, '2026-03-01 11:50:00'),
('快照-152845', 152845, '0xstate_hash_845', '{"total_tasks":125,"active_nodes":8,"pending_tx":12}', 'auto', 1, '2026-03-01 11:54:00'),
('手动快照-20260301', 152847, '0xstate_hash_847_manual', '{"total_tasks":128,"active_nodes":9,"pending_tx":5,"manual_note":"例行检查"}', 'manual', 1, '2026-03-01 12:00:00'),
('快照-152847', 152847, '0xstate_hash_847', '{"total_tasks":128,"active_nodes":9,"pending_tx":5}', 'auto', 0, '2026-03-01 11:58:00'),
('快照-152838', 152838, '0xstate_hash_838', '{"total_tasks":118,"active_nodes":10,"pending_tx":20}', 'auto', 1, '2026-03-01 11:40:00');

-- 安全审计日志测试数据
INSERT INTO audit_log (event_type, event_desc, operator, target_type, target_id, ip_address, risk_level, status, create_time) VALUES
('login', '用户admin登录系统', 'admin', 'user', '1', '192.168.1.100', 'low', 'normal', '2026-03-01 08:00:00'),
('task_create', '创建AI Agent任务：交通流量实时分析', 'admin', 'task', '3', '192.168.1.100', 'low', 'normal', '2026-02-27 17:00:00'),
('task_execute', '执行任务：智能建筑能耗探测任务，步骤1/5', 'admin', 'task', '1', '192.168.1.100', 'low', 'normal', '2026-02-01 09:00:00'),
('block_create', '新区块生成：高度152847', 'system', 'block', '5', '192.168.1.101', 'low', 'normal', '2026-03-01 11:58:00'),
('contract_deploy', '部署智能合约：ConcurrencyLock v1.0', 'admin', 'contract', '2', '192.168.1.100', 'medium', 'normal', '2026-02-15 14:00:00'),
('rollback', '任务9执行失败，回滚至步骤2', 'system', 'task', '9', '192.168.1.101', 'high', 'warning', '2026-02-22 09:45:00'),
('login', '用户zhangsan登录系统', 'zhangsan', 'user', '2', '192.168.1.200', 'low', 'normal', '2026-03-01 08:30:00'),
('task_execute', '任务6执行失败：跨链资产同步验证', 'admin', 'task', '6', '192.168.1.100', 'high', 'danger', '2026-02-20 16:15:00'),
('contract_deploy', '部署智能合约：StateSync v1.5', 'zhangsan', 'contract', '3', '192.168.1.200', 'medium', 'normal', '2026-02-20 09:00:00'),
('login', '用户zhouba登录失败（账号已禁用）', 'zhouba', 'user', '7', '192.168.1.50', 'medium', 'warning', '2026-03-01 09:00:00'),
('task_create', '创建AI Agent任务：多Agent协同决策测试', 'wangwu', 'task', '7', '192.168.1.150', 'low', 'normal', '2026-02-25 10:00:00'),
('block_create', '新区块生成：高度152848', 'system', 'block', '6', '192.168.1.101', 'low', 'normal', '2026-03-01 12:00:00');

-- 回滚记录测试数据
INSERT INTO rollback_record (task_id, rollback_reason, rollback_step, before_state, after_state, operator, status, create_time) VALUES
(9, '步骤4执行时节点故障，存储写入失败', 2, '{"current_step":4,"status":"running"}', '{"current_step":2,"status":"rollback"}', 'system', 'success', '2026-02-22 09:45:00'),
(6, '目标链节点响应超时，跨链同步失败', 1, '{"current_step":2,"status":"running"}', '{"current_step":1,"status":"failed"}', 'system', 'success', '2026-02-20 16:15:00'),
(9, '手动回滚测试，验证回滚机制', 3, '{"current_step":4,"status":"running"}', '{"current_step":3,"status":"rollback"}', 'admin', 'success', '2026-02-22 08:30:00'),
(6, '重试后再次超时', 0, '{"current_step":1,"status":"running"}', '{"current_step":0,"status":"failed"}', 'system', 'failed', '2026-02-20 16:30:00');

-- 安全告警测试数据
INSERT INTO security_alert (alert_type, alert_level, title, content, source, is_handled, handler, handle_time, handle_result, create_time) VALUES
('timeout', 'warning', '节点响应超时告警', '验证节点-武汉(192.168.1.107)超过2小时未响应心跳', '节点监控', 1, 'admin', '2026-02-28 22:00:00', '已联系机房运维，服务器硬件故障，正在维修', '2026-02-28 20:05:00'),
('conflict', 'warning', '事务冲突告警', '高并发场景下检测到12次事务冲突，超过阈值(10)', '并发监控', 1, 'zhangsan', '2026-03-01 15:30:00', '已切换为悲观锁策略，冲突已消除', '2026-03-01 15:05:00'),
('anomaly', 'critical', '异常交易检测', '检测到异常交易模式：短时间内从同一地址发起大量合约调用', '安全模块', 0, NULL, NULL, NULL, '2026-03-01 16:00:00'),
('intrusion', 'critical', '未授权访问尝试', '检测到来自外部IP(10.0.0.88)的多次未授权API访问尝试', '网络安全', 1, 'admin', '2026-03-01 10:00:00', '已加入IP黑名单并启动安全审查', '2026-03-01 09:30:00'),
('timeout', 'info', '区块同步延迟', '全节点-杭州区块同步延迟超过50个区块', '节点监控', 0, NULL, NULL, NULL, '2026-03-01 11:55:00'),
('anomaly', 'warning', 'CPU使用率异常', '全节点-杭州CPU使用率持续高于80%', '资源监控', 0, NULL, NULL, NULL, '2026-03-01 11:56:00'),
('conflict', 'info', '轻微事务冲突', '检测到2次事务冲突，低于阈值但需关注', '并发监控', 1, 'lisi', '2026-03-01 09:30:00', '正常范围内，已记录备查', '2026-03-01 09:05:00');

-- 系统日志测试数据
INSERT INTO sys_log (user_id, username, operation, method, params, ip, status, create_time) VALUES
(1, 'admin', '用户登录', 'POST /api/auth/login', '{"username":"admin"}', '192.168.1.100', 1, '2026-03-01 08:00:00'),
(1, 'admin', '查询用户列表', 'GET /api/user/list', '{"page":1,"pageSize":10}', '192.168.1.100', 1, '2026-03-01 08:05:00'),
(1, 'admin', '创建AI任务', 'POST /api/agent/task', '{"task_name":"交通流量实时分析"}', '192.168.1.100', 1, '2026-02-27 17:00:00'),
(2, 'zhangsan', '用户登录', 'POST /api/auth/login', '{"username":"zhangsan"}', '192.168.1.200', 1, '2026-03-01 08:30:00'),
(2, 'zhangsan', '查询区块列表', 'GET /api/blockchain/block/list', '{"page":1,"pageSize":10}', '192.168.1.200', 1, '2026-03-01 08:35:00'),
(1, 'admin', '部署智能合约', 'POST /api/blockchain/contract', '{"name":"ConcurrencyLock"}', '192.168.1.100', 1, '2026-02-15 14:00:00'),
(3, 'lisi', '用户登录', 'POST /api/auth/login', '{"username":"lisi"}', '192.168.1.150', 1, '2026-03-01 09:00:00'),
(1, 'admin', '修改并发策略', 'PUT /api/concurrency/strategy/1', '{"max_concurrency":150}', '192.168.1.100', 1, '2026-03-01 10:00:00'),
(1, 'admin', '执行AI分析', 'POST /api/agent/analysis', '{"task_id":1}', '192.168.1.100', 1, '2026-02-01 09:50:00'),
(7, 'zhouba', '用户登录', 'POST /api/auth/login', '{"username":"zhouba"}', '192.168.1.50', 0, '2026-03-01 09:00:00');
