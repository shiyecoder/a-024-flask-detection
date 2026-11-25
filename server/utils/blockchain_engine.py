# -*- coding: utf-8 -*-
"""
区块链引擎
实现简易区块链核心功能：区块生成、哈希计算、链验证等
"""
import hashlib
import json
import time
from datetime import datetime
from database import db
from models import BlockInfo, TransactionRecord


class Block:
    """区块类"""
    
    def __init__(self, height, prev_hash, transactions, miner_node='system'):
        """
        初始化区块
        :param height: 区块高度
        :param prev_hash: 上一区块哈希
        :param transactions: 交易列表
        :param miner_node: 出块节点
        """
        self.height = height
        self.prev_hash = prev_hash
        self.transactions = transactions
        self.miner_node = miner_node
        self.timestamp = datetime.now()
        self.nonce = 0
        self.merkle_root = self._calculate_merkle_root()
        self.block_hash = self._calculate_hash()
    
    def _calculate_hash(self):
        """计算区块哈希"""
        block_data = {
            'height': self.height,
            'prev_hash': self.prev_hash,
            'timestamp': self.timestamp.isoformat(),
            'merkle_root': self.merkle_root,
            'nonce': self.nonce
        }
        block_string = json.dumps(block_data, sort_keys=True)
        return '0x' + hashlib.sha256(block_string.encode()).hexdigest()
    
    def _calculate_merkle_root(self):
        """计算Merkle树根"""
        if not self.transactions:
            return '0x' + hashlib.sha256(b'empty').hexdigest()
        
        # 计算所有交易的哈希
        tx_hashes = []
        for tx in self.transactions:
            tx_string = json.dumps(tx, sort_keys=True)
            tx_hash = hashlib.sha256(tx_string.encode()).hexdigest()
            tx_hashes.append(tx_hash)
        
        # 逐层合并计算Merkle根
        while len(tx_hashes) > 1:
            if len(tx_hashes) % 2 != 0:
                tx_hashes.append(tx_hashes[-1])
            new_hashes = []
            for i in range(0, len(tx_hashes), 2):
                combined = tx_hashes[i] + tx_hashes[i + 1]
                new_hash = hashlib.sha256(combined.encode()).hexdigest()
                new_hashes.append(new_hash)
            tx_hashes = new_hashes
        
        return '0x' + tx_hashes[0]
    
    def mine(self, difficulty=2):
        """
        挖矿（工作量证明简化版）
        :param difficulty: 难度系数（前导零数量）
        """
        target = '0' * difficulty
        while self.block_hash[2:2 + difficulty] != target:
            self.nonce += 1
            self.block_hash = self._calculate_hash()
        return self.block_hash


class BlockchainEngine:
    """区块链引擎，管理区块链的核心操作"""
    
    @staticmethod
    def get_latest_block():
        """获取最新区块"""
        return BlockInfo.query.order_by(BlockInfo.block_height.desc()).first()
    
    @staticmethod
    def create_block(transactions, miner_node='主节点-北京'):
        """
        创建新区块并上链
        :param transactions: 交易数据列表
        :param miner_node: 出块节点名称
        :return: 新创建的区块信息
        """
        # 获取最新区块
        latest = BlockchainEngine.get_latest_block()
        new_height = (latest.block_height + 1) if latest else 1
        prev_hash = latest.block_hash if latest else '0x' + '0' * 64
        
        # 创建新区块
        block = Block(new_height, prev_hash, transactions, miner_node)
        block.mine(difficulty=2)  # 简化的工作量证明
        
        # 保存区块到数据库
        block_info = BlockInfo(
            block_height=block.height,
            block_hash=block.block_hash,
            prev_hash=block.prev_hash,
            timestamp=block.timestamp,
            transaction_count=len(transactions),
            block_size=len(json.dumps(transactions).encode()),
            miner_node=miner_node,
            nonce=block.nonce,
            merkle_root=block.merkle_root,
            status='confirmed'
        )
        db.session.add(block_info)
        
        # 保存交易记录
        for tx in transactions:
            tx_hash = '0x' + hashlib.sha256(json.dumps(tx, sort_keys=True).encode()).hexdigest()[:40]
            tx_record = TransactionRecord(
                tx_hash=tx_hash,
                block_id=block_info.id,
                from_address=tx.get('from', '0x0'),
                to_address=tx.get('to', '0x0'),
                tx_type=tx.get('type', 'state_update'),
                data=json.dumps(tx.get('data', {})),
                gas_used=tx.get('gas', 21000),
                status='success'
            )
            db.session.add(tx_record)
        
        db.session.commit()
        return block_info
    
    @staticmethod
    def verify_chain():
        """
        验证区块链完整性
        :return: (是否有效, 验证消息)
        """
        blocks = BlockInfo.query.order_by(BlockInfo.block_height.asc()).all()
        
        if not blocks:
            return True, "区块链为空，验证通过"
        
        for i in range(1, len(blocks)):
            current = blocks[i]
            previous = blocks[i - 1]
            
            # 验证前驱哈希是否匹配
            if current.prev_hash != previous.block_hash:
                return False, f"区块 {current.block_height} 的前驱哈希不匹配"
        
        return True, f"区块链验证通过，共 {len(blocks)} 个区块"
    
    @staticmethod
    def record_task_state(task_id, step, state, operator='system'):
        """
        将任务状态变更记录到区块链上
        :param task_id: 任务ID
        :param step: 步骤号
        :param state: 状态
        :param operator: 操作者
        :return: 交易哈希
        """
        transaction = {
            'from': f'0x_agent_{operator}',
            'to': '0xcontract001',
            'type': 'state_update',
            'data': {
                'task_id': task_id,
                'step': step,
                'state': state,
                'timestamp': datetime.now().isoformat()
            },
            'gas': 28000
        }
        
        # 创建包含此交易的新区块
        block_info = BlockchainEngine.create_block([transaction])
        return block_info.block_hash
