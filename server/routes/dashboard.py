# -*- coding: utf-8 -*-
"""
数据统计（首页仪表盘）路由模块
提供7个图表所需的统计数据
"""
from flask import Blueprint, jsonify
from models import (AgentTask, BlockchainNode, BlockInfo, TransactionRecord,
                    ConcurrencyMonitor, SecurityAlert, AuditLog)
from database import db
from utils.auth import login_required
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/stats', methods=['GET'])
@login_required
def get_dashboard_stats():
    """获取首页仪表盘统计数据"""
    
    # ===== 1. 基础统计卡片 =====
    total_tasks = AgentTask.query.count()
    running_tasks = AgentTask.query.filter_by(status='running').count()
    completed_tasks = AgentTask.query.filter_by(status='completed').count()
    total_nodes = BlockchainNode.query.count()
    active_nodes = BlockchainNode.query.filter_by(status='active').count()
    total_blocks = BlockInfo.query.count()
    total_transactions = TransactionRecord.query.count()
    unhandled_alerts = SecurityAlert.query.filter_by(is_handled=0).count()
    
    # ===== 2. 任务状态分布（饼图） =====
    task_status_data = []
    for status in ['pending', 'running', 'completed', 'failed', 'rollback']:
        count = AgentTask.query.filter_by(status=status).count()
        if count > 0:
            status_names = {
                'pending': '待执行', 'running': '执行中', 'completed': '已完成',
                'failed': '失败', 'rollback': '已回滚'
            }
            task_status_data.append({'name': status_names.get(status, status), 'value': count})
    
    # ===== 3. 节点状态统计（柱状图） =====
    node_status_data = {
        'categories': [],
        'values': []
    }
    for status in ['active', 'inactive', 'syncing']:
        count = BlockchainNode.query.filter_by(status=status).count()
        status_names = {'active': '活跃', 'inactive': '不活跃', 'syncing': '同步中'}
        node_status_data['categories'].append(status_names.get(status, status))
        node_status_data['values'].append(count)
    
    # 按节点类型统计
    node_type_data = []
    for ntype in ['full', 'light', 'validator']:
        count = BlockchainNode.query.filter_by(node_type=ntype).count()
        type_names = {'full': '全节点', 'light': '轻节点', 'validator': '验证节点'}
        node_type_data.append({'name': type_names.get(ntype, ntype), 'value': count})
    
    # ===== 4. 并发性能指标（最近12条监控数据） =====
    monitors = ConcurrencyMonitor.query.order_by(ConcurrencyMonitor.timestamp.desc()).limit(12).all()
    monitors.reverse()
    
    performance_data = {
        'timestamps': [],
        'tps': [],
        'latency': [],
        'throughput': [],
        'activeTasks': [],
        'cpuUsage': [],
        'memoryUsage': [],
        'conflicts': []
    }
    for m in monitors:
        performance_data['timestamps'].append(m.timestamp.strftime('%H:%M') if m.timestamp else '')
        performance_data['tps'].append(float(m.tps) if m.tps else 0)
        performance_data['latency'].append(m.avg_latency or 0)
        performance_data['throughput'].append(float(m.throughput) if m.throughput else 0)
        performance_data['activeTasks'].append(m.active_tasks or 0)
        performance_data['cpuUsage'].append(float(m.cpu_usage) if m.cpu_usage else 0)
        performance_data['memoryUsage'].append(float(m.memory_usage) if m.memory_usage else 0)
        performance_data['conflicts'].append(m.conflict_count or 0)
    
    # ===== 5. 交易类型分布（环形图） =====
    tx_type_data = []
    for tx_type in ['state_update', 'contract_call', 'contract_deploy', 'transfer']:
        count = TransactionRecord.query.filter_by(tx_type=tx_type).count()
        type_names = {
            'state_update': '状态更新', 'contract_call': '合约调用',
            'contract_deploy': '合约部署', 'transfer': '转账'
        }
        if count > 0:
            tx_type_data.append({'name': type_names.get(tx_type, tx_type), 'value': count})
    
    # ===== 6. 交易成功率统计（环形图） =====
    tx_success = TransactionRecord.query.filter_by(status='success').count()
    tx_failed = TransactionRecord.query.filter_by(status='failed').count()
    tx_pending = TransactionRecord.query.filter_by(status='pending').count()
    tx_success_data = [
        {'name': '成功', 'value': tx_success},
        {'name': '失败', 'value': tx_failed},
        {'name': '待确认', 'value': tx_pending}
    ]
    
    # ===== 7. 区块生成趋势（面积图） =====
    blocks = BlockInfo.query.order_by(BlockInfo.block_height.desc()).limit(10).all()
    blocks.reverse()
    block_trend_data = {
        'heights': [b.block_height for b in blocks],
        'txCounts': [b.transaction_count for b in blocks],
        'sizes': [b.block_size for b in blocks]
    }
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            # 基础统计
            'totalTasks': total_tasks,
            'runningTasks': running_tasks,
            'completedTasks': completed_tasks,
            'totalNodes': total_nodes,
            'activeNodes': active_nodes,
            'totalBlocks': total_blocks,
            'totalTransactions': total_transactions,
            'unhandledAlerts': unhandled_alerts,
            # 图表数据
            'taskStatusData': task_status_data,
            'nodeStatusData': node_status_data,
            'nodeTypeData': node_type_data,
            'performanceData': performance_data,
            'txTypeData': tx_type_data,
            'txSuccessData': tx_success_data,
            'blockTrendData': block_trend_data
        }
    })
