# -*- coding: utf-8 -*-
"""
区块链管理路由模块
节点管理、区块浏览、智能合约、交易记录
"""
from flask import Blueprint, request, jsonify, g, Response
import json
from models import BlockchainNode, BlockInfo, TransactionRecord, SmartContract
from database import db
from utils.auth import login_required
from utils.blockchain_engine import BlockchainEngine
from utils.ai_service import analyze_blockchain_status, analyze_blockchain_status_stream
from utils.operation_log import write_operation_log
from datetime import datetime

blockchain_bp = Blueprint('blockchain', __name__)


# ==================== 节点管理 ====================

@blockchain_bp.route('/node/list', methods=['GET'])
@login_required
def get_node_list():
    """获取节点列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    node_name = request.args.get('nodeName', '')
    node_type = request.args.get('nodeType', '')
    status = request.args.get('status', '')
    
    query = BlockchainNode.query
    if node_name:
        query = query.filter(BlockchainNode.node_name.like(f'%{node_name}%'))
    if node_type:
        query = query.filter(BlockchainNode.node_type == node_type)
    if status:
        query = query.filter(BlockchainNode.status == status)
    
    query = query.order_by(BlockchainNode.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [n.to_dict() for n in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@blockchain_bp.route('/node', methods=['POST'])
@login_required
def add_node():
    """新增节点"""
    data = request.get_json()
    node = BlockchainNode(
        node_name=data.get('nodeName'),
        node_address=data.get('nodeAddress'),
        node_port=data.get('nodePort', 30303),
        node_type=data.get('nodeType', 'full'),
        status='active',
        last_heartbeat=datetime.now()
    )
    db.session.add(node)
    db.session.commit()
    write_operation_log(g.username, f"新增节点:{node.node_name}", 1, data)
    return jsonify({'code': 200, 'msg': '节点添加成功'})


@blockchain_bp.route('/node/<int:node_id>', methods=['PUT'])
@login_required
def update_node(node_id):
    """修改节点"""
    node = BlockchainNode.query.get(node_id)
    if not node:
        return jsonify({'code': 400, 'msg': '节点不存在'})
    
    data = request.get_json()
    node.node_name = data.get('nodeName', node.node_name)
    node.node_address = data.get('nodeAddress', node.node_address)
    node.node_port = data.get('nodePort', node.node_port)
    node.node_type = data.get('nodeType', node.node_type)
    node.status = data.get('status', node.status)
    
    db.session.commit()
    write_operation_log(g.username, f"修改节点:{node.node_name}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@blockchain_bp.route('/node/<int:node_id>', methods=['DELETE'])
@login_required
def delete_node(node_id):
    """删除节点"""
    node = BlockchainNode.query.get(node_id)
    if not node:
        return jsonify({'code': 400, 'msg': '节点不存在'})
    
    db.session.delete(node)
    db.session.commit()
    write_operation_log(g.username, f"删除节点:{node.node_name}", 1)
    return jsonify({'code': 200, 'msg': '删除成功'})


@blockchain_bp.route('/node/start/<int:node_id>', methods=['POST'])
@login_required
def start_node(node_id):
    """启动节点"""
    node = BlockchainNode.query.get(node_id)
    if not node:
        return jsonify({'code': 400, 'msg': '节点不存在'})
    node.status = 'active'
    node.last_heartbeat = datetime.now()
    db.session.commit()
    write_operation_log(g.username, f"启动节点:{node.node_name}", 1)
    return jsonify({'code': 200, 'msg': '节点启动成功'})


@blockchain_bp.route('/node/stop/<int:node_id>', methods=['POST'])
@login_required
def stop_node(node_id):
    """停止节点"""
    node = BlockchainNode.query.get(node_id)
    if not node:
        return jsonify({'code': 400, 'msg': '节点不存在'})
    node.status = 'inactive'
    db.session.commit()
    write_operation_log(g.username, f"停止节点:{node.node_name}", 1)
    return jsonify({'code': 200, 'msg': '节点已停止'})


# ==================== 区块浏览 ====================

@blockchain_bp.route('/block/list', methods=['GET'])
@login_required
def get_block_list():
    """获取区块列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    status = request.args.get('status', '')
    
    query = BlockInfo.query
    if status:
        query = query.filter(BlockInfo.status == status)
    
    query = query.order_by(BlockInfo.block_height.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [b.to_dict() for b in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@blockchain_bp.route('/block/<int:block_id>', methods=['GET'])
@login_required
def get_block_detail(block_id):
    """获取区块详情"""
    block = BlockInfo.query.get(block_id)
    if not block:
        return jsonify({'code': 400, 'msg': '区块不存在'})
    
    # 获取区块中的交易
    txs = TransactionRecord.query.filter_by(block_id=block_id).all()
    
    block_dict = block.to_dict()
    block_dict['transactions'] = [tx.to_dict() for tx in txs]
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': block_dict
    })


@blockchain_bp.route('/block/verify', methods=['POST'])
@login_required
def verify_chain():
    """验证区块链完整性"""
    is_valid, message = BlockchainEngine.verify_chain()
    return jsonify({
        'code': 200,
        'msg': message,
        'data': {'isValid': is_valid, 'message': message}
    })


# ==================== 交易记录 ====================

@blockchain_bp.route('/transaction/list', methods=['GET'])
@login_required
def get_transaction_list():
    """获取交易记录列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    tx_type = request.args.get('txType', '')
    status = request.args.get('status', '')
    
    query = TransactionRecord.query
    if tx_type:
        query = query.filter(TransactionRecord.tx_type == tx_type)
    if status:
        query = query.filter(TransactionRecord.status == status)
    
    query = query.order_by(TransactionRecord.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [tx.to_dict() for tx in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


# ==================== 智能合约 ====================

@blockchain_bp.route('/contract/list', methods=['GET'])
@login_required
def get_contract_list():
    """获取智能合约列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    contract_name = request.args.get('contractName', '')
    status = request.args.get('status', '')
    
    query = SmartContract.query
    if contract_name:
        query = query.filter(SmartContract.contract_name.like(f'%{contract_name}%'))
    if status:
        query = query.filter(SmartContract.status == status)
    
    query = query.order_by(SmartContract.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': [c.to_dict() for c in pagination.items],
            'total': pagination.total,
            'page': page,
            'pageSize': page_size
        }
    })


@blockchain_bp.route('/contract', methods=['POST'])
@login_required
def add_contract():
    """部署智能合约"""
    data = request.get_json()
    
    contract = SmartContract(
        contract_name=data.get('contractName'),
        contract_code=data.get('contractCode', ''),
        abi_json=data.get('abiJson', ''),
        description=data.get('description', ''),
        version=data.get('version', '1.0'),
        deployer=data.get('deployer', ''),
        deploy_time=datetime.now(),
        contract_address='0x' + 'contract' + str(SmartContract.query.count() + 1).zfill(3)
    )
    db.session.add(contract)
    db.session.commit()
    write_operation_log(g.username, f"新增合约:{contract.contract_name}", 1, data)
    
    return jsonify({'code': 200, 'msg': '合约部署成功'})


@blockchain_bp.route('/contract/<int:contract_id>', methods=['PUT'])
@login_required
def update_contract(contract_id):
    """修改智能合约"""
    contract = SmartContract.query.get(contract_id)
    if not contract:
        return jsonify({'code': 400, 'msg': '合约不存在'})
    
    data = request.get_json()
    contract.contract_name = data.get('contractName', contract.contract_name)
    contract.contract_code = data.get('contractCode', contract.contract_code)
    contract.abi_json = data.get('abiJson', contract.abi_json)
    contract.description = data.get('description', contract.description)
    contract.version = data.get('version', contract.version)
    contract.status = data.get('status', contract.status)
    
    db.session.commit()
    write_operation_log(g.username, f"修改合约:{contract.contract_name}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@blockchain_bp.route('/contract/<int:contract_id>', methods=['DELETE'])
@login_required
def delete_contract(contract_id):
    """删除智能合约"""
    contract = SmartContract.query.get(contract_id)
    if not contract:
        return jsonify({'code': 400, 'msg': '合约不存在'})
    
    db.session.delete(contract)
    db.session.commit()
    write_operation_log(g.username, f"删除合约:{contract.contract_name}", 1)
    return jsonify({'code': 200, 'msg': '删除成功'})


@blockchain_bp.route('/contract/history/<int:contract_id>', methods=['GET'])
@login_required
def contract_history(contract_id):
    """获取合约执行历史（使用交易记录模拟）"""
    contract = SmartContract.query.get(contract_id)
    if not contract:
        return jsonify({'code': 400, 'msg': '合约不存在'})

    txs = TransactionRecord.query.filter_by(tx_type='contract_call').order_by(TransactionRecord.create_time.desc()).limit(20).all()
    history = []
    for idx, tx in enumerate(txs, 1):
        history.append({
            'id': idx,
            'txHash': tx.tx_hash,
            'method': 'execute',
            'caller': tx.from_address,
            'result': 'success' if tx.status == 'success' else 'failed',
            'gasUsed': tx.gas_used,
            'executeTime': tx.create_time.strftime('%Y-%m-%d %H:%M:%S') if tx.create_time else None
        })

    return jsonify({'code': 200, 'msg': '查询成功', 'data': {'list': history}})


@blockchain_bp.route('/analysis', methods=['POST'])
@login_required
def blockchain_analysis():
    """AI分析区块链状态"""
    nodes = [n.to_dict() for n in BlockchainNode.query.limit(5).all()]
    blocks = [b.to_dict() for b in BlockInfo.query.order_by(BlockInfo.block_height.desc()).limit(5).all()]
    
    result = analyze_blockchain_status(nodes, blocks)
    
    return jsonify({
        'code': 200,
        'msg': '分析完成',
        'data': {'analysis': result}
    })


@blockchain_bp.route('/analysis/stream', methods=['POST'])
@login_required
def blockchain_analysis_stream():
    """AI分析区块链状态（流式输出）"""
    nodes = [n.to_dict() for n in BlockchainNode.query.limit(5).all()]
    blocks = [b.to_dict() for b in BlockInfo.query.order_by(BlockInfo.block_height.desc()).limit(5).all()]

    def event(payload):
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    def generate():
        full_result = ''
        try:
            yield event({'type': 'start'})
            for chunk in analyze_blockchain_status_stream(nodes, blocks):
                if chunk:
                    full_result += chunk
                    yield event({'type': 'chunk', 'content': chunk})
            yield event({'type': 'done', 'result': full_result})
        except Exception as e:
            yield event({'type': 'error', 'message': str(e)})

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})
