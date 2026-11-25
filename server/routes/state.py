# -*- coding: utf-8 -*-
"""
状态同步与验证路由模块
状态快照、状态验证
"""
from flask import Blueprint, request, jsonify
from models import StateSnapshot
from database import db
from utils.auth import login_required
import hashlib
import json
from datetime import datetime

state_bp = Blueprint('state', __name__)


@state_bp.route('/snapshot/list', methods=['GET'])
@login_required
def get_snapshot_list():
    """获取状态快照列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    snapshot_type = request.args.get('snapshotType', '')
    is_verified = request.args.get('isVerified', '', type=str)
    
    query = StateSnapshot.query
    if snapshot_type:
        query = query.filter(StateSnapshot.snapshot_type == snapshot_type)
    if is_verified != '':
        query = query.filter(StateSnapshot.is_verified == int(is_verified))
    
    query = query.order_by(StateSnapshot.create_time.desc())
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


@state_bp.route('/snapshot', methods=['POST'])
@login_required
def create_snapshot():
    """创建状态快照"""
    data = request.get_json()
    
    # 生成状态哈希
    state_data = data.get('stateData', '{}')
    state_hash = '0x' + hashlib.sha256(state_data.encode()).hexdigest()
    
    snapshot = StateSnapshot(
        snapshot_name=data.get('snapshotName', f'快照-{datetime.now().strftime("%Y%m%d%H%M%S")}'),
        block_height=data.get('blockHeight', 0),
        state_hash=state_hash,
        state_data=state_data,
        snapshot_type=data.get('snapshotType', 'manual')
    )
    db.session.add(snapshot)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '快照创建成功'})


@state_bp.route('/snapshot/<int:snapshot_id>', methods=['DELETE'])
@login_required
def delete_snapshot(snapshot_id):
    """删除状态快照"""
    snapshot = StateSnapshot.query.get(snapshot_id)
    if not snapshot:
        return jsonify({'code': 400, 'msg': '快照不存在'})
    
    db.session.delete(snapshot)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '删除成功'})


@state_bp.route('/snapshot/<int:snapshot_id>', methods=['GET'])
@login_required
def get_snapshot_detail(snapshot_id):
    """获取快照详情"""
    snapshot = StateSnapshot.query.get(snapshot_id)
    if not snapshot:
        return jsonify({'code': 400, 'msg': '快照不存在'})
    return jsonify({'code': 200, 'msg': '查询成功', 'data': snapshot.to_dict()})


@state_bp.route('/verify/<int:snapshot_id>', methods=['POST'])
@login_required
def verify_state(snapshot_id):
    """验证状态一致性"""
    snapshot = StateSnapshot.query.get(snapshot_id)
    if not snapshot:
        return jsonify({'code': 400, 'msg': '快照不存在'})
    
    # 重新计算哈希并比对
    recalculated_hash = '0x' + hashlib.sha256(snapshot.state_data.encode()).hexdigest()
    is_valid = recalculated_hash == snapshot.state_hash
    
    snapshot.is_verified = 1 if is_valid else 0
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'msg': '验证通过' if is_valid else '验证失败：状态哈希不匹配',
        'data': {
            'isValid': is_valid,
            'stateHash': snapshot.state_hash,
            'recalculatedHash': recalculated_hash
        }
    })


@state_bp.route('/verify/batch', methods=['POST'])
@login_required
def batch_verify():
    """批量验证状态"""
    snapshots = StateSnapshot.query.order_by(StateSnapshot.create_time.desc()).limit(50).all()
    results = []
    
    for snapshot in snapshots:
        recalculated_hash = '0x' + hashlib.sha256(snapshot.state_data.encode()).hexdigest()
        is_valid = recalculated_hash == snapshot.state_hash
        snapshot.is_verified = 1 if is_valid else 0
        results.append({
            'id': snapshot.id,
            'item': snapshot.snapshot_name,
            'description': f'区块高度 {snapshot.block_height} 的快照校验',
            'passed': is_valid,
            'message': '状态哈希一致' if is_valid else '状态哈希不一致'
        })
    
    db.session.commit()
    
    passed = all(item['passed'] for item in results) if results else True
    summary = f'共校验{len(results)}个快照，通过{len([r for r in results if r["passed"]])}个'

    return jsonify({
        'code': 200,
        'msg': '批量验证完成',
        'data': {
            'passed': passed,
            'summary': summary,
            'details': results
        }
    })


@state_bp.route('/verify/list', methods=['GET'])
@login_required
def verify_history_list():
    """验证历史（基于快照记录生成）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)

    query = StateSnapshot.query.order_by(StateSnapshot.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)

    history = []
    for s in pagination.items:
        history.append({
            'id': s.id,
            'verifyType': '状态一致性',
            'passed': s.is_verified == 1,
            'summary': f'{s.snapshot_name} 验证{"通过" if s.is_verified == 1 else "未通过/未验证"}',
            'operator': 'system',
            'createTime': s.create_time.strftime('%Y-%m-%d %H:%M:%S') if s.create_time else None
        })

    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': history,
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })
