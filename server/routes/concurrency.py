# -*- coding: utf-8 -*-
"""
并发控制路由模块
策略配置、并发监控
"""
from flask import Blueprint, request, jsonify, Response
import json
from models import ConcurrencyStrategy, ConcurrencyMonitor
from database import db
from utils.auth import login_required
from utils.ai_service import analyze_concurrency_performance, analyze_concurrency_performance_stream

concurrency_bp = Blueprint('concurrency', __name__)


# ==================== 并发策略配置 ====================

@concurrency_bp.route('/strategy/list', methods=['GET'])
@login_required
def get_strategy_list():
    """获取并发策略列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    strategy_name = request.args.get('strategyName', '')
    lock_type = request.args.get('lockType', '')
    
    query = ConcurrencyStrategy.query
    if strategy_name:
        query = query.filter(ConcurrencyStrategy.strategy_name.like(f'%{strategy_name}%'))
    if lock_type:
        query = query.filter(ConcurrencyStrategy.lock_type == lock_type)
    
    query = query.order_by(ConcurrencyStrategy.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [s.to_dict() for s in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@concurrency_bp.route('/strategy', methods=['POST'])
@login_required
def add_strategy():
    """新增并发策略"""
    data = request.get_json()
    
    strategy = ConcurrencyStrategy(
        strategy_name=data.get('strategyName'),
        lock_type=data.get('lockType', 'optimistic'),
        isolation_level=data.get('isolationLevel', 'READ_COMMITTED'),
        max_concurrency=data.get('maxConcurrency', 100),
        timeout=data.get('timeout', 30000),
        retry_count=data.get('retryCount', 3),
        description=data.get('description', ''),
        is_default=data.get('isDefault', 0)
    )
    db.session.add(strategy)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '新增成功'})


@concurrency_bp.route('/strategy/<int:strategy_id>', methods=['PUT'])
@login_required
def update_strategy(strategy_id):
    """修改并发策略"""
    strategy = ConcurrencyStrategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'code': 400, 'msg': '策略不存在'})
    
    data = request.get_json()
    strategy.strategy_name = data.get('strategyName', strategy.strategy_name)
    strategy.lock_type = data.get('lockType', strategy.lock_type)
    strategy.isolation_level = data.get('isolationLevel', strategy.isolation_level)
    strategy.max_concurrency = data.get('maxConcurrency', strategy.max_concurrency)
    strategy.timeout = data.get('timeout', strategy.timeout)
    strategy.retry_count = data.get('retryCount', strategy.retry_count)
    strategy.description = data.get('description', strategy.description)
    strategy.is_default = data.get('isDefault', strategy.is_default)
    strategy.status = data.get('status', strategy.status)
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': '修改成功'})


@concurrency_bp.route('/strategy/<int:strategy_id>', methods=['DELETE'])
@login_required
def delete_strategy(strategy_id):
    """删除并发策略"""
    strategy = ConcurrencyStrategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'code': 400, 'msg': '策略不存在'})
    
    if strategy.is_default:
        return jsonify({'code': 400, 'msg': '默认策略不可删除'})
    
    db.session.delete(strategy)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '删除成功'})


# ==================== 并发监控 ====================

@concurrency_bp.route('/monitor/list', methods=['GET'])
@login_required
def get_monitor_list():
    """获取并发监控数据（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = ConcurrencyMonitor.query.order_by(ConcurrencyMonitor.timestamp.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [m.to_dict() for m in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@concurrency_bp.route('/monitor/latest', methods=['GET'])
@login_required
def get_latest_monitor():
    """获取最新监控数据（用于图表）"""
    limit = request.args.get('limit', 12, type=int)
    monitors = ConcurrencyMonitor.query.order_by(ConcurrencyMonitor.timestamp.desc()).limit(limit).all()
    monitors.reverse()  # 按时间正序
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': [m.to_dict() for m in monitors]
    })


@concurrency_bp.route('/monitor/analysis', methods=['POST'])
@login_required
def monitor_analysis():
    """AI分析并发性能"""
    monitors = ConcurrencyMonitor.query.order_by(ConcurrencyMonitor.timestamp.desc()).limit(12).all()
    monitor_data = [m.to_dict() for m in monitors]
    
    result = analyze_concurrency_performance(monitor_data)
    
    return jsonify({
        'code': 200,
        'msg': '分析完成',
        'data': {'analysis': result}
    })


@concurrency_bp.route('/monitor/analysis/stream', methods=['POST'])
@login_required
def monitor_analysis_stream():
    """AI分析并发性能（流式输出）"""
    monitors = ConcurrencyMonitor.query.order_by(ConcurrencyMonitor.timestamp.desc()).limit(12).all()
    monitor_data = [m.to_dict() for m in monitors]

    def event(payload):
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    def generate():
        full_result = ''
        try:
            yield event({'type': 'start'})
            for chunk in analyze_concurrency_performance_stream(monitor_data):
                if chunk:
                    full_result += chunk
                    yield event({'type': 'chunk', 'content': chunk})
            yield event({'type': 'done', 'result': full_result})
        except Exception as e:
            yield event({'type': 'error', 'message': str(e)})

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})
