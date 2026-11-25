# -*- coding: utf-8 -*-
"""
菜单管理路由模块
菜单的增删改查、树形结构
"""
from flask import Blueprint, request, jsonify, g
from models import SysMenu
from database import db
from utils.auth import login_required
from utils.operation_log import write_operation_log

menu_bp = Blueprint('menu', __name__)


def build_menu_tree(menus, parent_id=0):
    """
    构建菜单树形结构
    :param menus: 菜单列表
    :param parent_id: 父菜单ID
    :return: 树形结构列表
    """
    tree = []
    for menu in menus:
        if menu['parentId'] == parent_id:
            children = build_menu_tree(menus, menu['id'])
            menu_item = dict(menu)
            if children:
                menu_item['children'] = children
            tree.append(menu_item)
    return tree


@menu_bp.route('/list', methods=['GET'])
@login_required
def get_menu_list():
    """获取菜单列表（树形结构）"""
    menu_name = request.args.get('menuName', '')
    
    query = SysMenu.query
    if menu_name:
        query = query.filter(SysMenu.menu_name.like(f'%{menu_name}%'))
    
    menus = [m.to_dict() for m in query.order_by(SysMenu.sort_order).all()]
    
    # 如果有搜索条件，返回平铺列表；否则返回树形结构
    if menu_name:
        tree = menus
    else:
        tree = build_menu_tree(menus)
    
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': tree
    })


@menu_bp.route('/tree', methods=['GET'])
@login_required
def get_menu_tree():
    """获取菜单树（用于角色菜单分配等）"""
    menus = [m.to_dict() for m in SysMenu.query.order_by(SysMenu.sort_order).all()]
    tree = build_menu_tree(menus)
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': tree
    })


@menu_bp.route('', methods=['POST'])
@login_required
def add_menu():
    """新增菜单"""
    data = request.get_json()
    
    menu = SysMenu(
        parent_id=data.get('parentId', 0),
        menu_name=data.get('menuName'),
        path=data.get('path', ''),
        component=data.get('component', ''),
        icon=data.get('icon', ''),
        sort_order=data.get('sortOrder', 0),
        menu_type=data.get('menuType', 2),
        visible=data.get('visible', 1),
        status=data.get('status', 1)
    )
    db.session.add(menu)
    db.session.commit()
    write_operation_log(g.username, f"新增菜单:{menu.menu_name}", 1, data)
    
    return jsonify({'code': 200, 'msg': '新增成功'})


@menu_bp.route('/<int:menu_id>', methods=['PUT'])
@login_required
def update_menu(menu_id):
    """修改菜单"""
    menu = SysMenu.query.get(menu_id)
    if not menu:
        return jsonify({'code': 400, 'msg': '菜单不存在'})
    
    data = request.get_json()
    menu.parent_id = data.get('parentId', menu.parent_id)
    menu.menu_name = data.get('menuName', menu.menu_name)
    menu.path = data.get('path', menu.path)
    menu.component = data.get('component', menu.component)
    menu.icon = data.get('icon', menu.icon)
    menu.sort_order = data.get('sortOrder', menu.sort_order)
    menu.menu_type = data.get('menuType', menu.menu_type)
    menu.visible = data.get('visible', menu.visible)
    menu.status = data.get('status', menu.status)
    
    db.session.commit()
    write_operation_log(g.username, f"修改菜单:{menu.menu_name}", 1, data)
    return jsonify({'code': 200, 'msg': '修改成功'})


@menu_bp.route('/<int:menu_id>', methods=['DELETE'])
@login_required
def delete_menu(menu_id):
    """删除菜单（同时删除子菜单）"""
    menu = SysMenu.query.get(menu_id)
    if not menu:
        return jsonify({'code': 400, 'msg': '菜单不存在'})
    
    # 检查是否有子菜单
    children = SysMenu.query.filter_by(parent_id=menu_id).all()
    if children:
        return jsonify({'code': 400, 'msg': '存在子菜单，请先删除子菜单'})
    
    db.session.delete(menu)
    db.session.commit()
    write_operation_log(g.username, f"删除菜单:{menu.menu_name}", 1)
    return jsonify({'code': 200, 'msg': '删除成功'})
