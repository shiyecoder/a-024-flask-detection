# -*- coding: utf-8 -*-
"""
系统配置文件
包含数据库、AI、文件上传等配置
"""
import os

class Config:
    """系统配置类"""
    
    # ==================== 应用基础配置 ====================
    SECRET_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'
    DEBUG = True
    
    # ==================== 数据库配置 ====================
    # MySQL数据库连接配置
    DB_HOST = '127.0.0.1'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = '123456'
    DB_NAME = 'blockchain_agent'
    DB_CHARSET = 'utf8mb4'
    
    # SQLAlchemy配置
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset={DB_CHARSET}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # ==================== AI大模型配置 ====================
    AI_PROVIDER = 'tongyi'
    AI_API_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'
    AI_API_URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
    AI_MODEL = 'qwen-turbo'
    
    # ==================== 文件上传配置 ====================
    # 文件保存到D盘根目录
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blockchain_uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'pdf', 'doc', 'docx', 'xls', 'xlsx'}
    
    # ==================== JWT配置 ====================
    JWT_SECRET = 'blockchain-agent-jwt-secret'
    JWT_EXPIRATION = 7200  # Token有效期2小时（秒）
    
    # ==================== 服务端口配置 ====================
    SERVER_PORT = 8081
