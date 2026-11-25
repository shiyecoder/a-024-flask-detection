# -*- coding: utf-8 -*-
"""
数据库初始化与连接管理
使用Flask-SQLAlchemy进行ORM操作
"""
from flask_sqlalchemy import SQLAlchemy

# 创建SQLAlchemy实例
db = SQLAlchemy()

def init_db(app):
    """
    初始化数据库连接
    :param app: Flask应用实例
    """
    db.init_app(app)
    
    with app.app_context():
        # 导入所有模型以确保表创建
        import models
        # 创建所有表（如果不存在）
        db.create_all()
