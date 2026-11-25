# -*- coding: utf-8 -*-
"""
文件上传路由模块
处理图片和文件的上传，保存到D盘根目录
"""
import os
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify, send_from_directory
from config import Config
from utils.auth import login_required

upload_bp = Blueprint('upload', __name__)


def allowed_file(filename):
    """
    检查文件扩展名是否允许
    :param filename: 文件名
    :return: 是否允许
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@upload_bp.route('/file', methods=['POST'])
@login_required
def upload_file():
    """
    通用文件上传接口
    文件保存到D盘根目录的blockchain_uploads文件夹
    """
    if 'file' not in request.files:
        return jsonify({'code': 400, 'msg': '未选择文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'msg': '未选择文件'})
    
    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'msg': '不支持的文件格式'})
    
    # 生成唯一文件名，按日期分目录
    ext = file.filename.rsplit('.', 1)[1].lower()
    date_dir = datetime.now().strftime('%Y%m%d')
    save_dir = os.path.join(Config.UPLOAD_FOLDER, date_dir)
    
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
    
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(save_dir, unique_name)
    
    file.save(save_path)
    
    # 返回可访问的文件路径
    file_url = f"/api/upload/preview/{date_dir}/{unique_name}"
    
    return jsonify({
        'code': 200,
        'msg': '上传成功',
        'data': {
            'url': file_url,
            'name': file.filename,
            'path': save_path
        }
    })


@upload_bp.route('/preview/<path:filepath>', methods=['GET'])
def preview_file(filepath):
    """
    文件预览/下载接口
    :param filepath: 文件相对路径
    """
    # 从D盘上传目录提供文件
    full_dir = os.path.join(Config.UPLOAD_FOLDER, os.path.dirname(filepath))
    filename = os.path.basename(filepath)
    
    if not os.path.exists(os.path.join(full_dir, filename)):
        return jsonify({'code': 404, 'msg': '文件不存在'}), 404
    
    return send_from_directory(full_dir, filename)
