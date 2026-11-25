# -*- coding: utf-8 -*-
"""
认证路由模块
处理用户登录、注册、获取用户信息等
"""
from flask import Blueprint, request, jsonify
from models import SysUser, SysRole, SysMenu, SysRoleMenu, SysLog
from database import db
from utils.auth import generate_token, login_required
import hashlib
from flask import g

auth_bp = Blueprint('auth', __name__)


def md5_hash(text):
    """MD5加密"""
    return hashlib.md5(text.encode()).hexdigest()


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录接口"""
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'})
    
    # 查询用户
    user = SysUser.query.filter_by(username=username).first()
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    # 验证密码（MD5）
    if user.password != md5_hash(password):
        # 记录登录失败日志
        log = SysLog(user_id=user.id, username=username, operation='登录失败',
                     method='POST /api/auth/login', ip=request.remote_addr, status=0)
        db.session.add(log)
        db.session.commit()
        return jsonify({'code': 400, 'msg': '密码错误'})
    
    # 检查用户状态
    if user.status != 1:
        return jsonify({'code': 400, 'msg': '账号已被禁用，请联系管理员'})
    
    # 生成Token
    token = generate_token(user.id, user.username, user.role_id)
    
    # 记录登录成功日志
    log = SysLog(user_id=user.id, username=username, operation='用户登录',
                 method='POST /api/auth/login', ip=request.remote_addr, status=1)
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'msg': '登录成功',
        'data': {
            'token': token,
            'userInfo': user.to_dict()
        }
    })


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册接口"""
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    nickname = data.get('nickname', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    
    if not username or not password:
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'})
    
    # 检查用户名是否已存在
    existing = SysUser.query.filter_by(username=username).first()
    if existing:
        return jsonify({'code': 400, 'msg': '用户名已存在'})
    
    # 创建新用户（默认普通用户角色）
    user = SysUser(
        username=username,
        password=md5_hash(password),
        nickname=nickname or username,
        email=email,
        phone=phone,
        role_id=3  # 默认普通用户角色
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '注册成功'})


@auth_bp.route('/info', methods=['GET'])
@login_required
def get_user_info():
    """获取当前登录用户信息"""
    user = SysUser.query.get(g.user_id)
    if not user:
        return jsonify({'code': 400, 'msg': '用户不存在'})
    
    # 获取角色信息
    role = SysRole.query.get(user.role_id) if user.role_id else None
    
    # 获取用户菜单权限
    menus = []
    if user.role_id:
        menu_ids = [rm.menu_id for rm in SysRoleMenu.query.filter_by(role_id=user.role_id).all()]
        if menu_ids:
            menus = [m.to_dict() for m in SysMenu.query.filter(SysMenu.id.in_(menu_ids), SysMenu.status == 1).order_by(SysMenu.sort_order).all()]
    
    user_info = user.to_dict()
    user_info['roleName'] = role.role_name if role else ''
    user_info['roleKey'] = role.role_key if role else ''
    
    return jsonify({
        'code': 200,
        'msg': '获取成功',
        'data': {
            'userInfo': user_info,
            'menus': menus
        }
    })


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    """修改密码"""
    data = request.get_json()
    old_password = data.get('oldPassword', '')
    new_password = data.get('newPassword', '')
    
    if not old_password or not new_password:
        return jsonify({'code': 400, 'msg': '请输入原密码和新密码'})
    
    user = SysUser.query.get(g.user_id)
    if user.password != md5_hash(old_password):
        return jsonify({'code': 400, 'msg': '原密码错误'})
    
    user.password = md5_hash(new_password)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '密码修改成功'})
