# -*- coding: utf-8 -*-
"""
AI Agent任务管理路由模块
任务的增删改查、执行、AI分析
"""
from flask import Blueprint, request, jsonify, g, Response, stream_with_context
from models import AgentTask, AgentTaskStep
from database import db
from utils.auth import login_required
from utils.ai_service import analyze_task, analyze_task_stream
from utils.blockchain_engine import BlockchainEngine
from utils.operation_log import write_operation_log
from datetime import datetime
import json

task_bp = Blueprint('task', __name__)

TARGET_URL_PREFIX = '[TARGET_URL]'


def split_target_url_and_desc(description):
    """从description中拆分目标地址和描述正文"""
    text = description or ''
    if text.startswith(TARGET_URL_PREFIX):
        lines = text.split('\n', 1)
        header = lines[0]
        body = lines[1] if len(lines) > 1 else ''
        target_url = header.replace(TARGET_URL_PREFIX, '', 1).strip()
        return target_url, body
    return '', text


def merge_target_url_and_desc(target_url, description):
    """将目标地址与描述正文合并存储到description字段"""
    clean_desc = description or ''
    if target_url:
        return f"{TARGET_URL_PREFIX}{target_url}\n{clean_desc}" if clean_desc else f"{TARGET_URL_PREFIX}{target_url}"
    return clean_desc


def enrich_task_dict(task_dict):
    """为前端补充targetUrl并返回干净description"""
    target_url, clean_desc = split_target_url_and_desc(task_dict.get('description', ''))
    task_dict['targetUrl'] = target_url
    task_dict['description'] = clean_desc
    return task_dict


@task_bp.route('/list', methods=['GET'])
@login_required
def get_task_list():
    """获取任务列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    task_name = request.args.get('taskName', '')
    task_type = request.args.get('taskType', '')
    status = request.args.get('status', '')
    exec_strategy = request.args.get('execStrategy', '')
    
    query = AgentTask.query
    if task_name:
        query = query.filter(AgentTask.task_name.like(f'%{task_name}%'))
    if task_type:
        query = query.filter(AgentTask.task_type == task_type)
    if status:
        query = query.filter(AgentTask.status == status)
    if exec_strategy:
        query = query.filter(AgentTask.exec_strategy == exec_strategy)
    
    query = query.order_by(AgentTask.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [enrich_task_dict(t.to_dict()) for t in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@task_bp.route('/<int:task_id>', methods=['GET'])
@login_required
def get_task_detail(task_id):
    """获取任务详情（含步骤）"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    steps = AgentTaskStep.query.filter_by(task_id=task_id).order_by(AgentTaskStep.step_order).all()
    
    task_dict = enrich_task_dict(task.to_dict())
    task_dict['steps'] = [s.to_dict() for s in steps]
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': task_dict
    })


@task_bp.route('', methods=['POST'])
@login_required
def add_task():
    """新增任务"""
    data = request.get_json()
    
    task = AgentTask(
        task_name=data.get('taskName'),
        task_type=data.get('taskType', 'explore'),
        description=merge_target_url_and_desc(data.get('targetUrl', ''), data.get('description', '')),
        exec_strategy=data.get('execStrategy', 'sequential'),
        priority=data.get('priority', 5),
        total_steps=data.get('totalSteps', 1),
        creator_id=g.user_id
    )
    db.session.add(task)
    db.session.commit()
    write_operation_log(g.username, f"新增任务:{task.task_name}", 1, data)
    
    # 创建任务步骤
    steps = data.get('steps', [])
    for i, step in enumerate(steps):
        task_step = AgentTaskStep(
            task_id=task.id,
            step_order=i + 1,
            step_name=step.get('stepName', f'步骤{i+1}'),
            step_type=step.get('stepType', 'request'),
            input_data=step.get('inputData', '')
        )
        db.session.add(task_step)
    
    db.session.commit()
    
    # 将任务创建记录到区块链上
    try:
        BlockchainEngine.record_task_state(task.id, 0, 'created', g.username)
    except Exception as e:
        pass  # 区块链记录失败不影响任务创建
    
    return jsonify({'code': 200, 'msg': '任务创建成功', 'data': {'id': task.id}})


@task_bp.route('/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    """修改任务"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    data = request.get_json()
    old_target_url, old_desc = split_target_url_and_desc(task.description)
    task.task_name = data.get('taskName', task.task_name)
    task.task_type = data.get('taskType', task.task_type)
    task.description = merge_target_url_and_desc(
        data.get('targetUrl', old_target_url),
        data.get('description', old_desc)
    )
    task.exec_strategy = data.get('execStrategy', task.exec_strategy)
    task.priority = data.get('priority', task.priority)
    task.total_steps = data.get('totalSteps', task.total_steps)
    
    db.session.commit()
    write_operation_log(g.username, f"修改任务:{task.task_name}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@task_bp.route('/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """删除任务（同时删除步骤）"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    AgentTaskStep.query.filter_by(task_id=task_id).delete()
    db.session.delete(task)
    db.session.commit()
    write_operation_log(g.username, f"删除任务:{task.task_name}", 1)
    return jsonify({'code': 200, 'msg': '删除成功'})


@task_bp.route('/execute/<int:task_id>', methods=['POST'])
@login_required
def execute_task(task_id):
    """执行任务（模拟执行）"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    if task.status == 'running':
        return jsonify({'code': 400, 'msg': '任务正在执行中'})
    
    # 更新任务状态为执行中
    task.status = 'running'
    task.start_time = datetime.now()
    task.current_step = 1
    db.session.commit()
    write_operation_log(g.username, f"执行任务:{task.task_name}", 1)
    
    # 记录到区块链
    try:
        BlockchainEngine.record_task_state(task.id, 1, 'running', g.username)
    except Exception:
        pass
    
    return jsonify({'code': 200, 'msg': '任务已开始执行'})


@task_bp.route('/analysis/<int:task_id>', methods=['POST'])
@login_required
def ai_analysis(task_id):
    """AI智能分析任务"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    # 调用AI大模型进行分析
    task_data = task.to_dict()
    steps = AgentTaskStep.query.filter_by(task_id=task_id).order_by(AgentTaskStep.step_order).all()
    task_data['steps'] = [s.to_dict() for s in steps]
    
    analysis_result = analyze_task(task_data)
    
    # 保存分析结果
    task.ai_analysis = analysis_result
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'msg': 'AI分析完成',
        'data': {
            'analysis': analysis_result,
            'result': analysis_result
        }
    })


@task_bp.route('/analysis/stream/<int:task_id>', methods=['POST'])
@login_required
def ai_analysis_stream(task_id):
    """AI智能分析任务（真正的流式输出）"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})

    task_data = enrich_task_dict(task.to_dict())
    steps = AgentTaskStep.query.filter_by(task_id=task_id).order_by(AgentTaskStep.step_order).all()
    task_data['steps'] = [s.to_dict() for s in steps]

    def event(payload):
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    def generate():
        full_result = ''
        try:
            yield event({'type': 'start'})
            for chunk in analyze_task_stream(task_data):
                if chunk:
                    full_result += chunk
                    yield event({'type': 'chunk', 'content': chunk})

            task.ai_analysis = full_result
            db.session.commit()
            yield event({'type': 'done', 'result': full_result})
        except Exception as e:
            yield event({'type': 'error', 'message': str(e)})

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )


@task_bp.route('/rollback/<int:task_id>', methods=['POST'])
@login_required
def rollback_task(task_id):
    """回滚任务"""
    task = AgentTask.query.get(task_id)
    if not task:
        return jsonify({'code': 400, 'msg': '任务不存在'})
    
    data = request.get_json()
    target_step = data.get('targetStep', 0)
    reason = data.get('reason', '手动回滚')
    
    before_state = json.dumps({'current_step': task.current_step, 'status': task.status})
    
    task.current_step = target_step
    task.status = 'rollback'
    
    after_state = json.dumps({'current_step': target_step, 'status': 'rollback'})
    
    from models import RollbackRecord
    rollback = RollbackRecord(
        task_id=task_id,
        rollback_reason=reason,
        rollback_step=target_step,
        before_state=before_state,
        after_state=after_state,
        operator=g.username,
        status='success'
    )
    db.session.add(rollback)
    db.session.commit()
    
    # 记录到区块链
    try:
        BlockchainEngine.record_task_state(task.id, target_step, 'rollback', g.username)
    except Exception:
        pass
    
    return jsonify({'code': 200, 'msg': '任务已回滚'})
