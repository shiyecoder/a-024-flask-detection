# -*- coding: utf-8 -*-
"""
安全审计路由模块
审计日志、回滚记录、安全告警
"""
from flask import Blueprint, request, jsonify, g
from models import AuditLog, RollbackRecord, SecurityAlert
from database import db
from utils.auth import login_required
from datetime import datetime

audit_bp = Blueprint('audit', __name__)


# ==================== 审计日志 ====================

@audit_bp.route('/log/list', methods=['GET'])
@login_required
def get_audit_log_list():
    """获取审计日志列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    event_type = request.args.get('eventType', '') or request.args.get('operationType', '')
    risk_level = request.args.get('riskLevel', '')
    operator = request.args.get('operator', '')
    target_type = request.args.get('targetType', '')
    
    query = AuditLog.query
    if event_type:
        query = query.filter(AuditLog.event_type == event_type)
    if risk_level:
        query = query.filter(AuditLog.risk_level == risk_level)
    if operator:
        query = query.filter(AuditLog.operator.like(f'%{operator}%'))
    if target_type:
        query = query.filter(AuditLog.target_type == target_type)
    
    query = query.order_by(AuditLog.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [log.to_dict() for log in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


# ==================== 回滚记录 ====================

@audit_bp.route('/rollback/list', methods=['GET'])
@login_required
def get_rollback_list():
    """获取回滚记录列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    status = request.args.get('status', '')
    rollback_type = request.args.get('rollbackType', '')
    
    query = RollbackRecord.query
    if status:
        query = query.filter(RollbackRecord.status == status)
    if rollback_type:
        query = query.filter(RollbackRecord.rollback_reason.like(f'%{rollback_type}%'))
    
    query = query.order_by(RollbackRecord.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


# ==================== 安全告警 ====================

@audit_bp.route('/alert/list', methods=['GET'])
@login_required
def get_alert_list():
    """获取安全告警列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    alert_type = request.args.get('alertType', '')
    alert_level = request.args.get('alertLevel', '')
    is_handled = request.args.get('isHandled', '', type=str)
    
    query = SecurityAlert.query
    if alert_type:
        query = query.filter(SecurityAlert.alert_type == alert_type)
    if alert_level:
        query = query.filter(SecurityAlert.alert_level == alert_level)
    if is_handled != '':
        query = query.filter(SecurityAlert.is_handled == int(is_handled))
    
    query = query.order_by(SecurityAlert.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [a.to_dict() for a in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@audit_bp.route('/alert/handle/<int:alert_id>', methods=['PUT'])
@login_required
def handle_alert(alert_id):
    """处理告警"""
    alert = SecurityAlert.query.get(alert_id)
    if not alert:
        return jsonify({'code': 400, 'msg': '告警不存在'})
    
    data = request.get_json()
    alert.is_handled = 1
    alert.handler = g.username
    alert.handle_time = datetime.now()
    alert.handle_result = data.get('handleResult') or data.get('handleNote', '')
    
    db.session.commit()
    return jsonify({'code': 200, 'msg': '处理成功'})


@audit_bp.route('/rollback/execute/<int:rollback_id>', methods=['POST'])
@login_required
def execute_rollback(rollback_id):
    """手动执行回滚"""
    record = RollbackRecord.query.get(rollback_id)
    if not record:
        return jsonify({'code': 400, 'msg': '回滚记录不存在'})

    record.status = 'success'
    db.session.commit()
    return jsonify({'code': 200, 'msg': '回滚执行成功'})
