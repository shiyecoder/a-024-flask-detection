# -*- coding: utf-8 -*-
"""
用户管理路由模块
用户的增删改查、状态管理、密码重置
"""
from flask import Blueprint, request, jsonify, g
from models import SysUser, SysRole
from database import db
from utils.auth import login_required
from utils.operation_log import write_operation_log
import hashlib

user_bp = Blueprint('user', __name__)


def md5_hash(text):
    """MD5加密"""
    return hashlib.md5(text.encode()).hexdigest()


@user_bp.route('/list', methods=['GET'])
@login_required
def get_user_list():
    """获取用户列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    username = request.args.get('username', '')
    status = request.args.get('status', '', type=str)
    role_id = request.args.get('roleId', '', type=str)
    
    # 构建查询条件
    query = SysUser.query
    if username:
        query = query.filter(SysUser.username.like(f'%{username}%'))
    if status != '':
        query = query.filter(SysUser.status == int(status))
    if role_id != '':
        query = query.filter(SysUser.role_id == int(role_id))
    
    # 分页查询
    query = query.order_by(SysUser.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    # 获取角色名称映射
    roles = {r.id: r.role_name for r in SysRole.query.all()}
    
    users = []
    for user in pagination.items:
        user_dict = user.to_dict()
        user_dict['roleName'] = roles.get(user.role_id, '')
        users.append(user_dict)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': users,
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@user_bp.route('', methods=['POST'])
@login_required
def add_user():
    """新增用户"""
    data = request.get_json()
    
    # 检查用户名唯一
    if SysUser.query.filter_by(username=data.get('username')).first():
        return jsonify({'code': 400, 'msg': '用户名已存在'})
    
    user = SysUser(
        username=data.get('username'),
        password=md5_hash(data.get('password', '123456')),
        nickname=data.get('nickname', ''),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        gender=data.get('gender', 0),
        status=data.get('status', 1),
        role_id=data.get('roleId')
    )
    db.session.add(user)
    db.session.commit()
    write_operation_log(g.username, f"新增用户:{user.username}", 1, data)
    
    return jsonify({'code': 200, 'msg': '新增成功'})


@user_bp.route('/<int:user_id>', methods=['PUT'])
@login_required
def update_user(user_id):
    """修改用户信息"""
    user = SysUser.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    data = request.get_json()
    user.nickname = data.get('nickname', user.nickname)
    user.email = data.get('email', user.email)
    user.phone = data.get('phone', user.phone)
    user.gender = data.get('gender', user.gender)
    user.status = data.get('status', user.status)
    user.role_id = data.get('roleId', user.role_id)
    user.avatar = data.get('avatar', user.avatar)
    
    db.session.commit()
    write_operation_log(g.username, f"修改用户:{user.username}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@login_required
def delete_user(user_id):
    """删除用户"""
    user = SysUser.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    if user.username == 'admin':
        return jsonify({'code': 400, 'msg': '不能删除管理员账号'})
    
    db.session.delete(user)
    db.session.commit()
    write_operation_log(g.username, f"删除用户:{user.username}", 1)
    return jsonify({'code': 200, 'msg': '删除成功'})


@user_bp.route('/resetPwd/<int:user_id>', methods=['PUT'])
@login_required
def reset_password(user_id):
    """重置用户密码为123456"""
    user = SysUser.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    user.password = md5_hash('123456')
    db.session.commit()
    write_operation_log(g.username, f"重置密码:{user.username}", 1)
    return jsonify({'code': 200, 'msg': '密码已重置为123456'})


@user_bp.route('/status/<int:user_id>', methods=['PUT'])
@login_required
def change_status(user_id):
    """切换用户状态"""
    user = SysUser.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    data = request.get_json()
    user.status = data.get('status', user.status)
    db.session.commit()
    write_operation_log(g.username, f"修改用户状态:{user.username}", 1, data)
    return jsonify({'code': 200, 'msg': '状态修改成功'})
