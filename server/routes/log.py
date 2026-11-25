# -*- coding: utf-8 -*-
"""
系统日志路由模块
"""
from flask import Blueprint, request, jsonify
from models import SysLog
from database import db
from utils.auth import login_required

log_bp = Blueprint('log', __name__)


@log_bp.route('/list', methods=['GET'])
@login_required
def get_log_list():
    """获取系统日志列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    username = request.args.get('username', '')
    operation = request.args.get('operation', '') or request.args.get('module', '')
    status = request.args.get('status', '', type=str)
    
    query = SysLog.query
    if username:
        query = query.filter(SysLog.username.like(f'%{username}%'))
    if operation:
        query = query.filter(SysLog.operation.like(f'%{operation}%'))
    if status != '':
        query = query.filter(SysLog.status == int(status))
    
    query = query.order_by(SysLog.create_time.desc())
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


@log_bp.route('/<int:log_id>', methods=['DELETE'])
@login_required
def delete_log(log_id):
    """删除日志"""
    log = SysLog.query.get(log_id)
    if log:
        db.session.delete(log)
        db.session.commit()
    return jsonify({'code': 200, 'msg': '删除成功'})


@log_bp.route('/clear', methods=['DELETE'])
@login_required
def clear_logs():
    """清空日志"""
    SysLog.query.delete()
    db.session.commit()
    return jsonify({'code': 200, 'msg': '日志已清空'})
