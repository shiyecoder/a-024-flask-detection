# -*- coding: utf-8 -*-
"""
角色管理路由模块
角色的增删改查、角色菜单分配
"""
from flask import Blueprint, request, jsonify, g
from models import SysRole, SysRoleMenu, SysMenu
from database import db
from utils.auth import login_required
from utils.operation_log import write_operation_log

role_bp = Blueprint('role', __name__)


@role_bp.route('/list', methods=['GET'])
@login_required
def get_role_list():
    """获取角色列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    role_name = request.args.get('roleName', '')
    status = request.args.get('status', '', type=str)
    
    query = SysRole.query
    if role_name:
        query = query.filter(SysRole.role_name.like(f'%{role_name}%'))
    if status != '':
        query = query.filter(SysRole.status == int(status))
    
    query = query.order_by(SysRole.create_time.desc())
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


@role_bp.route('/all', methods=['GET'])
@login_required
def get_all_roles():
    """获取所有角色（用于下拉选择）"""
    roles = SysRole.query.filter_by(status=1).all()
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': [r.to_dict() for r in roles]
    })


@role_bp.route('', methods=['POST'])
@login_required
def add_role():
    """新增角色"""
    data = request.get_json()
    
    if SysRole.query.filter_by(role_key=data.get('roleKey')).first():
        return jsonify({'code': 400, 'msg': '角色标识已存在'})
    
    role = SysRole(
        role_name=data.get('roleName'),
        role_key=data.get('roleKey'),
        description=data.get('description', ''),
        status=data.get('status', 1)
    )
    db.session.add(role)
    db.session.commit()
    write_operation_log(g.username, f"新增角色:{role.role_name}", 1, data)
    
    return jsonify({'code': 200, 'msg': '新增成功'})


@role_bp.route('/<int:role_id>', methods=['PUT'])
@login_required
def update_role(role_id):
    """修改角色"""
    role = SysRole.query.get(role_id)
    if not role:
        return jsonify({'code': 400, 'msg': '角色不存在'})
    
    data = request.get_json()
    role.role_name = data.get('roleName', role.role_name)
    role.description = data.get('description', role.description)
    role.status = data.get('status', role.status)
    
    db.session.commit()
    write_operation_log(g.username, f"修改角色:{role.role_name}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@role_bp.route('/<int:role_id>', methods=['DELETE'])
@login_required
def delete_role(role_id):
    """删除角色"""
    role = SysRole.query.get(role_id)
    if not role:
        return jsonify({'code': 400, 'msg': '角色不存在'})
    
    if role.role_key in ['super_admin', 'admin']:
        return jsonify({'code': 400, 'msg': '系统内置角色不可删除'})
    
    # 删除角色菜单关联
    SysRoleMenu.query.filter_by(role_id=role_id).delete()
    db.session.delete(role)
    db.session.commit()
    write_operation_log(g.username, f"删除角色:{role.role_name}", 1)
    
    return jsonify({'code': 200, 'msg': '删除成功'})


@role_bp.route('/menus/<int:role_id>', methods=['GET'])
@login_required
def get_role_menus(role_id):
    """获取角色已分配的菜单ID列表"""
    menu_ids = [rm.menu_id for rm in SysRoleMenu.query.filter_by(role_id=role_id).all()]
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': menu_ids
    })


@role_bp.route('/menus/<int:role_id>', methods=['PUT'])
@login_required
def assign_menus(role_id):
    """为角色分配菜单"""
    role = SysRole.query.get(role_id)
    if not role:
        return jsonify({'code': 400, 'msg': '角色不存在'})
    
    data = request.get_json()
    menu_ids = data.get('menuIds', [])
    
    # 先删除原有菜单关联
    SysRoleMenu.query.filter_by(role_id=role_id).delete()
    
    # 添加新的菜单关联
    for menu_id in menu_ids:
        rm = SysRoleMenu(role_id=role_id, menu_id=menu_id)
        db.session.add(rm)
    
    db.session.commit()
    write_operation_log(g.username, f"分配菜单权限:角色ID={role_id}", 1, {'menuIds': menu_ids})
    return jsonify({'code': 200, 'msg': '菜单分配成功'})
