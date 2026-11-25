# -*- coding: utf-8 -*-
"""
系统操作日志工具
用于记录登录外的增删改操作日志
"""
from flask import request
from models import SysLog
from database import db


def write_operation_log(username, operation, status=1, params=None):
    """写入系统操作日志"""
    try:
        method = f"{request.method} {request.path}"
        log = SysLog(
            username=username,
            operation=operation,
            method=method,
            params=params if isinstance(params, str) else (str(params) if params is not None else ''),
            ip=request.remote_addr,
            status=status
        )
        db.session.add(log)
        db.session.commit()
    except Exception:
        db.session.rollback()
