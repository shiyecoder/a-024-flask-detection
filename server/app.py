# -*- coding: utf-8 -*-
"""
面向AI Agent探测式负载的区块链并发控制系统 - 后端服务
主应用入口文件
"""
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import db, init_db
from routes.auth import auth_bp
from routes.user import user_bp
from routes.role import role_bp
from routes.menu import menu_bp
from routes.log import log_bp
from routes.task import task_bp
from routes.blockchain import blockchain_bp
from routes.concurrency import concurrency_bp
from routes.state import state_bp
from routes.audit import audit_bp
from routes.dashboard import dashboard_bp
from routes.upload import upload_bp
import os

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(Config)
    
    # 初始化CORS，允许跨域
    CORS(app, supports_credentials=True)
    
    # 初始化数据库
    init_db(app)
    
    # 注册蓝图（路由模块）
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(role_bp, url_prefix='/api/role')
    app.register_blueprint(menu_bp, url_prefix='/api/menu')
    app.register_blueprint(log_bp, url_prefix='/api/log')
    app.register_blueprint(task_bp, url_prefix='/api/agent/task')
    app.register_blueprint(blockchain_bp, url_prefix='/api/blockchain')
    app.register_blueprint(concurrency_bp, url_prefix='/api/concurrency')
    app.register_blueprint(state_bp, url_prefix='/api/state')
    app.register_blueprint(audit_bp, url_prefix='/api/audit')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(upload_bp, url_prefix='/api/upload')
    
    # 全局错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'code': 404, 'msg': '接口不存在'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500
    
    # 确保上传目录存在（D盘根目录）
    upload_dir = Config.UPLOAD_FOLDER
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    return app

if __name__ == '__main__':
    app = create_app()
    # 后端端口使用8081
    app.run(host='0.0.0.0', port=8081, debug=True)
