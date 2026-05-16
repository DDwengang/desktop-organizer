import os
import subprocess
import webbrowser

import config
from config import ITEM_TYPE_EXE, ITEM_TYPE_FILE, ITEM_TYPE_URL
from models.launch_group import LaunchGroup
from storage.json_store import read_json, write_json


def load_groups() -> list:
    """从 JSON 加载所有启动组。"""
    data = read_json(config.LAUNCH_GROUPS_FILE, default={"groups": []})
    return [LaunchGroup.from_dict(g) for g in data.get("groups", [])]


def save_groups(groups: list):
    """将所有启动组保存到 JSON。"""
    payload = {"groups": [g.to_dict() for g in groups]}
    write_json(config.LAUNCH_GROUPS_FILE, payload)


def add_group(name: str) -> LaunchGroup:
    """添加新的启动组。"""
    groups = load_groups()
    group = LaunchGroup(name=name)
    groups.append(group)
    save_groups(groups)
    return group


def delete_group(group_id: str):
    """删除指定启动组。"""
    groups = load_groups()
    groups = [g for g in groups if g.id != group_id]
    save_groups(groups)


def update_group_name(group_id: str, new_name: str):
    """修改启动组名称。"""
    groups = load_groups()
    for g in groups:
        if g.id == group_id:
            g.name = new_name
            break
    save_groups(groups)


def add_item_to_group(group_id: str, item):
    """向启动组添加条目。"""
    groups = load_groups()
    for g in groups:
        if g.id == group_id:
            g.add_item(item)
            break
    save_groups(groups)


def remove_item_from_group(group_id: str, item_id: str):
    """从启动组移除条目。"""
    groups = load_groups()
    for g in groups:
        if g.id == group_id:
            g.remove_item(item_id)
            break
    save_groups(groups)


def launch_group(group: LaunchGroup) -> list:
    """一键启动组内所有条目，返回错误信息列表。"""
    errors = []
    for item in group.items:
        try:
            if item.item_type == ITEM_TYPE_URL:
                webbrowser.open(item.path)
            elif item.item_type == ITEM_TYPE_EXE:
                subprocess.Popen([item.path])
            elif item.item_type == ITEM_TYPE_FILE:
                if os.path.exists(item.path):
                    os.startfile(item.path)
                else:
                    errors.append(f"文件不存在: {item.path}")
            else:
                errors.append(f"未知类型: {item.item_type}")
        except Exception as e:
            errors.append(f"启动失败 [{item.name}]: {str(e)}")
    return errors
