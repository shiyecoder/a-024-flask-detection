# -*- coding: utf-8 -*-
"""
数据库模型定义
定义系统中所有数据表对应的ORM模型
"""
from database import db
from datetime import datetime


class SysUser(db.Model):
    """用户表模型"""
    __tablename__ = 'sys_user'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment='用户ID')
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='密码')
    nickname = db.Column(db.String(50), comment='昵称')
    avatar = db.Column(db.String(500), comment='头像路径')
    email = db.Column(db.String(100), comment='邮箱')
    phone = db.Column(db.String(20), comment='手机号')
    gender = db.Column(db.SmallInteger, default=0, comment='性别 0未知 1男 2女')
    status = db.Column(db.SmallInteger, default=1, comment='状态 0禁用 1启用')
    role_id = db.Column(db.BigInteger, comment='角色ID')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'email': self.email,
            'phone': self.phone,
            'gender': self.gender,
            'status': self.status,
            'roleId': self.role_id,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class SysRole(db.Model):
    """角色表模型"""
    __tablename__ = 'sys_role'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment='角色ID')
    role_name = db.Column(db.String(50), nullable=False, comment='角色名称')
    role_key = db.Column(db.String(50), unique=True, nullable=False, comment='角色标识')
    description = db.Column(db.String(200), comment='角色描述')
    status = db.Column(db.SmallInteger, default=1, comment='状态 0禁用 1启用')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'roleName': self.role_name,
            'roleKey': self.role_key,
            'description': self.description,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class SysMenu(db.Model):
    """菜单表模型"""
    __tablename__ = 'sys_menu'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment='菜单ID')
    parent_id = db.Column(db.BigInteger, default=0, comment='父菜单ID')
    menu_name = db.Column(db.String(50), nullable=False, comment='菜单名称')
    path = db.Column(db.String(200), comment='路由路径')
    component = db.Column(db.String(200), comment='组件路径')
    icon = db.Column(db.String(50), comment='菜单图标')
    sort_order = db.Column(db.Integer, default=0, comment='排序')
    menu_type = db.Column(db.SmallInteger, default=1, comment='类型 1目录 2菜单 3按钮')
    visible = db.Column(db.SmallInteger, default=1, comment='是否显示')
    status = db.Column(db.SmallInteger, default=1, comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'parentId': self.parent_id,
            'menuName': self.menu_name,
            'path': self.path,
            'component': self.component,
            'icon': self.icon,
            'sortOrder': self.sort_order,
            'menuType': self.menu_type,
            'visible': self.visible,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class SysRoleMenu(db.Model):
    """角色菜单关联表"""
    __tablename__ = 'sys_role_menu'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    role_id = db.Column(db.BigInteger, nullable=False, comment='角色ID')
    menu_id = db.Column(db.BigInteger, nullable=False, comment='菜单ID')


class SysLog(db.Model):
    """系统操作日志表"""
    __tablename__ = 'sys_log'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, comment='操作用户ID')
    username = db.Column(db.String(50), comment='操作用户名')
    operation = db.Column(db.String(200), comment='操作内容')
    method = db.Column(db.String(200), comment='请求方法')
    params = db.Column(db.Text, comment='请求参数')
    ip = db.Column(db.String(50), comment='IP地址')
    status = db.Column(db.SmallInteger, default=1, comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='操作时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'username': self.username,
            'operation': self.operation,
            'method': self.method,
            'params': self.params,
            'ip': self.ip,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class AgentTask(db.Model):
    """AI Agent任务表"""
    __tablename__ = 'agent_task'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    task_name = db.Column(db.String(200), nullable=False, comment='任务名称')
    task_type = db.Column(db.String(50), comment='任务类型')
    description = db.Column(db.Text, comment='任务描述')
    exec_strategy = db.Column(db.String(20), default='sequential', comment='执行策略')
    priority = db.Column(db.Integer, default=5, comment='优先级')
    status = db.Column(db.String(20), default='pending', comment='状态')
    total_steps = db.Column(db.Integer, default=1, comment='总步骤数')
    current_step = db.Column(db.Integer, default=0, comment='当前步骤')
    result = db.Column(db.Text, comment='执行结果')
    ai_analysis = db.Column(db.Text, comment='AI分析结果')
    creator_id = db.Column(db.BigInteger, comment='创建人ID')
    start_time = db.Column(db.DateTime, comment='开始时间')
    end_time = db.Column(db.DateTime, comment='结束时间')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskName': self.task_name,
            'taskType': self.task_type,
            'description': self.description,
            'execStrategy': self.exec_strategy,
            'priority': self.priority,
            'status': self.status,
            'totalSteps': self.total_steps,
            'currentStep': self.current_step,
            'result': self.result,
            'aiAnalysis': self.ai_analysis,
            'creatorId': self.creator_id,
            'startTime': self.start_time.strftime('%Y-%m-%d %H:%M:%S') if self.start_time else None,
            'endTime': self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else None,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class AgentTaskStep(db.Model):
    """任务步骤表"""
    __tablename__ = 'agent_task_step'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    task_id = db.Column(db.BigInteger, nullable=False, comment='任务ID')
    step_order = db.Column(db.Integer, nullable=False, comment='步骤序号')
    step_name = db.Column(db.String(200), comment='步骤名称')
    step_type = db.Column(db.String(50), comment='步骤类型')
    input_data = db.Column(db.Text, comment='输入数据')
    output_data = db.Column(db.Text, comment='输出数据')
    status = db.Column(db.String(20), default='pending', comment='状态')
    block_hash = db.Column(db.String(255), comment='关联区块哈希')
    exec_time = db.Column(db.Integer, default=0, comment='执行耗时(ms)')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'stepOrder': self.step_order,
            'stepName': self.step_name,
            'stepType': self.step_type,
            'inputData': self.input_data,
            'outputData': self.output_data,
            'status': self.status,
            'blockHash': self.block_hash,
            'execTime': self.exec_time,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class BlockchainNode(db.Model):
    """区块链节点表"""
    __tablename__ = 'blockchain_node'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    node_name = db.Column(db.String(100), nullable=False, comment='节点名称')
    node_address = db.Column(db.String(200), nullable=False, comment='节点地址')
    node_port = db.Column(db.Integer, comment='节点端口')
    node_type = db.Column(db.String(20), default='full', comment='节点类型')
    status = db.Column(db.String(20), default='active', comment='状态')
    block_height = db.Column(db.BigInteger, default=0, comment='区块高度')
    connected_peers = db.Column(db.Integer, default=0, comment='连接节点数')
    cpu_usage = db.Column(db.Float, default=0, comment='CPU使用率')
    memory_usage = db.Column(db.Float, default=0, comment='内存使用率')
    last_heartbeat = db.Column(db.DateTime, comment='最后心跳时间')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'nodeName': self.node_name,
            'nodeAddress': self.node_address,
            'nodePort': self.node_port,
            'nodeType': self.node_type,
            'status': self.status,
            'blockHeight': self.block_height,
            'connectedPeers': self.connected_peers,
            'cpuUsage': float(self.cpu_usage) if self.cpu_usage else 0,
            'memoryUsage': float(self.memory_usage) if self.memory_usage else 0,
            'lastHeartbeat': self.last_heartbeat.strftime('%Y-%m-%d %H:%M:%S') if self.last_heartbeat else None,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class BlockInfo(db.Model):
    """区块信息表"""
    __tablename__ = 'block_info'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    block_height = db.Column(db.BigInteger, nullable=False, comment='区块高度')
    block_hash = db.Column(db.String(255), nullable=False, comment='区块哈希')
    prev_hash = db.Column(db.String(255), comment='上一区块哈希')
    timestamp = db.Column(db.DateTime, comment='时间戳')
    transaction_count = db.Column(db.Integer, default=0, comment='交易数量')
    block_size = db.Column(db.Integer, default=0, comment='区块大小')
    miner_node = db.Column(db.String(100), comment='出块节点')
    nonce = db.Column(db.BigInteger, default=0, comment='随机数')
    merkle_root = db.Column(db.String(255), comment='Merkle树根')
    status = db.Column(db.String(20), default='confirmed', comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'blockHeight': self.block_height,
            'blockHash': self.block_hash,
            'prevHash': self.prev_hash,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S') if self.timestamp else None,
            'transactionCount': self.transaction_count,
            'blockSize': self.block_size,
            'minerNode': self.miner_node,
            'nonce': self.nonce,
            'merkleRoot': self.merkle_root,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class TransactionRecord(db.Model):
    """交易记录表"""
    __tablename__ = 'transaction_record'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    tx_hash = db.Column(db.String(255), nullable=False, comment='交易哈希')
    block_id = db.Column(db.BigInteger, comment='所属区块ID')
    from_address = db.Column(db.String(255), comment='发送地址')
    to_address = db.Column(db.String(255), comment='接收地址')
    tx_type = db.Column(db.String(50), comment='交易类型')
    data = db.Column(db.Text, comment='交易数据')
    gas_used = db.Column(db.Integer, default=0, comment='Gas消耗')
    status = db.Column(db.String(20), default='success', comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'txHash': self.tx_hash,
            'blockId': self.block_id,
            'fromAddress': self.from_address,
            'toAddress': self.to_address,
            'txType': self.tx_type,
            'data': self.data,
            'gasUsed': self.gas_used,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class SmartContract(db.Model):
    """智能合约表"""
    __tablename__ = 'smart_contract'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    contract_name = db.Column(db.String(100), nullable=False, comment='合约名称')
    contract_address = db.Column(db.String(255), comment='合约地址')
    contract_code = db.Column(db.Text, comment='合约代码')
    abi_json = db.Column(db.Text, comment='ABI定义')
    description = db.Column(db.Text, comment='合约描述')
    version = db.Column(db.String(20), default='1.0', comment='版本号')
    status = db.Column(db.String(20), default='active', comment='状态')
    deployer = db.Column(db.String(100), comment='部署者')
    deploy_tx_hash = db.Column(db.String(255), comment='部署交易哈希')
    deploy_time = db.Column(db.DateTime, comment='部署时间')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'contractName': self.contract_name,
            'contractAddress': self.contract_address,
            'contractCode': self.contract_code,
            'abiJson': self.abi_json,
            'description': self.description,
            'version': self.version,
            'status': self.status,
            'deployer': self.deployer,
            'deployTxHash': self.deploy_tx_hash,
            'deployTime': self.deploy_time.strftime('%Y-%m-%d %H:%M:%S') if self.deploy_time else None,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class ConcurrencyStrategy(db.Model):
    """并发控制策略表"""
    __tablename__ = 'concurrency_strategy'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    strategy_name = db.Column(db.String(100), nullable=False, comment='策略名称')
    lock_type = db.Column(db.String(50), default='optimistic', comment='锁类型')
    isolation_level = db.Column(db.String(50), default='READ_COMMITTED', comment='隔离级别')
    max_concurrency = db.Column(db.Integer, default=100, comment='最大并发数')
    timeout = db.Column(db.Integer, default=30000, comment='超时时间')
    retry_count = db.Column(db.Integer, default=3, comment='重试次数')
    description = db.Column(db.Text, comment='策略描述')
    is_default = db.Column(db.SmallInteger, default=0, comment='是否默认')
    status = db.Column(db.SmallInteger, default=1, comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'strategyName': self.strategy_name,
            'lockType': self.lock_type,
            'isolationLevel': self.isolation_level,
            'maxConcurrency': self.max_concurrency,
            'timeout': self.timeout,
            'retryCount': self.retry_count,
            'description': self.description,
            'isDefault': self.is_default,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class ConcurrencyMonitor(db.Model):
    """并发监控记录表"""
    __tablename__ = 'concurrency_monitor'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    timestamp = db.Column(db.DateTime, default=datetime.now, comment='记录时间')
    active_tasks = db.Column(db.Integer, default=0, comment='活跃任务数')
    waiting_locks = db.Column(db.Integer, default=0, comment='等待锁数')
    conflict_count = db.Column(db.Integer, default=0, comment='冲突次数')
    tps = db.Column(db.Float, default=0, comment='每秒交易数')
    avg_latency = db.Column(db.Integer, default=0, comment='平均延迟')
    throughput = db.Column(db.Float, default=0, comment='吞吐量')
    cpu_usage = db.Column(db.Float, default=0, comment='CPU使用率')
    memory_usage = db.Column(db.Float, default=0, comment='内存使用率')
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S') if self.timestamp else None,
            'activeTasks': self.active_tasks,
            'waitingLocks': self.waiting_locks,
            'conflictCount': self.conflict_count,
            'tps': float(self.tps) if self.tps else 0,
            'avgLatency': self.avg_latency,
            'throughput': float(self.throughput) if self.throughput else 0,
            'cpuUsage': float(self.cpu_usage) if self.cpu_usage else 0,
            'memoryUsage': float(self.memory_usage) if self.memory_usage else 0,
        }


class StateSnapshot(db.Model):
    """状态快照表"""
    __tablename__ = 'state_snapshot'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    snapshot_name = db.Column(db.String(100), comment='快照名称')
    block_height = db.Column(db.BigInteger, comment='关联区块高度')
    state_hash = db.Column(db.String(255), comment='状态哈希')
    state_data = db.Column(db.Text, comment='状态数据')
    snapshot_type = db.Column(db.String(20), default='auto', comment='类型')
    is_verified = db.Column(db.SmallInteger, default=0, comment='是否已验证')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'snapshotName': self.snapshot_name,
            'blockHeight': self.block_height,
            'stateHash': self.state_hash,
            'stateData': self.state_data,
            'snapshotType': self.snapshot_type,
            'isVerified': self.is_verified,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class AuditLog(db.Model):
    """安全审计日志表"""
    __tablename__ = 'audit_log'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    event_type = db.Column(db.String(50), comment='事件类型')
    event_desc = db.Column(db.String(500), comment='事件描述')
    operator = db.Column(db.String(100), comment='操作人')
    target_type = db.Column(db.String(50), comment='目标类型')
    target_id = db.Column(db.String(100), comment='目标ID')
    before_data = db.Column(db.Text, comment='变更前数据')
    after_data = db.Column(db.Text, comment='变更后数据')
    ip_address = db.Column(db.String(50), comment='IP地址')
    risk_level = db.Column(db.String(20), default='low', comment='风险等级')
    status = db.Column(db.String(20), default='normal', comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='操作时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'eventType': self.event_type,
            'eventDesc': self.event_desc,
            'operator': self.operator,
            'targetType': self.target_type,
            'targetId': self.target_id,
            'beforeData': self.before_data,
            'afterData': self.after_data,
            'ipAddress': self.ip_address,
            'riskLevel': self.risk_level,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class RollbackRecord(db.Model):
    """回滚记录表"""
    __tablename__ = 'rollback_record'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    task_id = db.Column(db.BigInteger, comment='关联任务ID')
    rollback_reason = db.Column(db.Text, comment='回滚原因')
    rollback_step = db.Column(db.Integer, comment='回滚到的步骤')
    before_state = db.Column(db.Text, comment='回滚前状态')
    after_state = db.Column(db.Text, comment='回滚后状态')
    operator = db.Column(db.String(100), comment='操作人')
    status = db.Column(db.String(20), default='success', comment='状态')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='操作时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'rollbackReason': self.rollback_reason,
            'rollbackStep': self.rollback_step,
            'beforeState': self.before_state,
            'afterState': self.after_state,
            'operator': self.operator,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class SecurityAlert(db.Model):
    """安全告警表"""
    __tablename__ = 'security_alert'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    alert_type = db.Column(db.String(50), comment='告警类型')
    alert_level = db.Column(db.String(20), default='warning', comment='告警等级')
    title = db.Column(db.String(200), comment='告警标题')
    content = db.Column(db.Text, comment='告警内容')
    source = db.Column(db.String(100), comment='告警来源')
    is_handled = db.Column(db.SmallInteger, default=0, comment='是否已处理')
    handler = db.Column(db.String(50), comment='处理人')
    handle_time = db.Column(db.DateTime, comment='处理时间')
    handle_result = db.Column(db.Text, comment='处理结果')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='告警时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'alertType': self.alert_type,
            'alertLevel': self.alert_level,
            'title': self.title,
            'content': self.content,
            'source': self.source,
            'isHandled': self.is_handled,
            'handler': self.handler,
            'handleTime': self.handle_time.strftime('%Y-%m-%d %H:%M:%S') if self.handle_time else None,
            'handleResult': self.handle_result,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }
