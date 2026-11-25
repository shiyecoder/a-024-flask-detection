# -*- coding: utf-8 -*-
"""
JWT Token工具类
用于生成和验证Token，以及登录认证装饰器
"""
import jwt
import datetime
from functools import wraps
from flask import request, jsonify, g
from config import Config


def generate_token(user_id, username, role_id):
    """
    生成JWT Token
    :param user_id: 用户ID
    :param username: 用户名
    :param role_id: 角色ID
    :return: Token字符串
    """
    payload = {
        'user_id': user_id,
        'username': username,
        'role_id': role_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=Config.JWT_EXPIRATION),
        'iat': datetime.datetime.utcnow()
    }
    token = jwt.encode(payload, Config.JWT_SECRET, algorithm='HS256')
    return token


def verify_token(token):
    """
    验证JWT Token
    :param token: Token字符串
    :return: 解码后的payload或None
    """
    try:
        payload = jwt.decode(token, Config.JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def login_required(f):
    """
    登录认证装饰器
    在需要登录才能访问的接口上使用
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '')
        if token.startswith('Bearer '):
            token = token[7:]
        
        if not token:
            return jsonify({'code': 401, 'msg': '请先登录'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'code': 401, 'msg': 'Token已过期，请重新登录'}), 401
        
        # 将用户信息存入g对象，供后续使用
        g.user_id = payload.get('user_id')
        g.username = payload.get('username')
        g.role_id = payload.get('role_id')
        
        return f(*args, **kwargs)
    return decorated
