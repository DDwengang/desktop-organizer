import os
import shutil

import config
from models.organizer_history import OrganizerHistory
from storage.json_store import read_json, write_json


def get_category(filename: str) -> str:
    """根据文件名返回分类名称。"""
    ext = os.path.splitext(filename)[1].lower()
    return config.CATEGORY_MAP.get(ext, "其他")


def scan_desktop(desktop_path: str) -> list:
    """扫描桌面文件，返回文件路径列表（排除文件夹和系统文件）。"""
    if not os.path.exists(desktop_path):
        return []

    files = []
    for entry in os.listdir(desktop_path):
        full_path = os.path.join(desktop_path, entry)
        if not os.path.isfile(full_path):
            continue
        # 排除桌面整理根目录本身和隐藏文件
        if entry.startswith(".") or entry == config.ORGANIZE_FOLDER_NAME:
            continue
        files.append(full_path)
    return files


def classify_files(files: list) -> dict:
    """将文件列表按扩展名分类，返回 {category: [paths]}。"""
    result = {}
    for path in files:
        category = get_category(os.path.basename(path))
        result.setdefault(category, []).append(path)
    return result


def _ensure_unique_target(target_path: str) -> str:
    """若目标路径已存在，则自动添加序号后缀。"""
    if not os.path.exists(target_path):
        return target_path
    base, ext = os.path.splitext(target_path)
    counter = 1
    while True:
        new_path = f"{base} ({counter}){ext}"
        if not os.path.exists(new_path):
            return new_path
        counter += 1


def organize_desktop(desktop_path: str) -> tuple:
    """整理桌面文件，返回 (历史记录, 错误列表)。"""
    history = OrganizerHistory()
    errors = []
    files = scan_desktop(desktop_path)
    if not files:
        return history, errors

    organize_root = os.path.join(desktop_path, config.ORGANIZE_FOLDER_NAME)
    if not os.path.exists(organize_root):
        os.makedirs(organize_root)

    classified = classify_files(files)
    for category, paths in classified.items():
        category_dir = os.path.join(organize_root, category)
        if not os.path.exists(category_dir):
            os.makedirs(category_dir)
        for src in paths:
            filename = os.path.basename(src)
            target = os.path.join(category_dir, filename)
            target = _ensure_unique_target(target)
            try:
                shutil.move(src, target)
                history.add_move(source=src, target=target)
            except Exception as e:
                errors.append(f"移动失败 {filename}: {str(e)}")

    # 保存历史记录
    write_json(config.ORGANIZER_HISTORY_FILE, history.to_dict())
    return history, errors


def load_history() -> OrganizerHistory:
    """加载最近一次整理历史。"""
    data = read_json(config.ORGANIZER_HISTORY_FILE, default={})
    return OrganizerHistory.from_dict(data)


def undo_last_operation() -> list:
    """撤销最近一次整理，返回错误列表。"""
    history = load_history()
    errors = []
    if history.is_empty():
        return errors

    for record in history.moves:
        if not os.path.exists(record.target):
            errors.append(f"目标文件已不存在: {record.target}")
            continue
        try:
            shutil.move(record.target, record.source)
        except Exception as e:
            errors.append(f"撤销失败 {record.target}: {str(e)}")

    # 清空历史
    write_json(config.ORGANIZER_HISTORY_FILE, OrganizerHistory().to_dict())
    return errors


def preview_rename(category_dir: str, prefix: str, start_num: int) -> list:
    """预览成组命名结果，返回 [(旧名, 新名), ...]。"""
    if not os.path.exists(category_dir):
        return []

    files = [f for f in os.listdir(category_dir) if os.path.isfile(os.path.join(category_dir, f))]
    files.sort()
    previews = []
    num = start_num
    for filename in files:
        _, ext = os.path.splitext(filename)
        new_name = f"{prefix}_{num:03d}{ext}"
        previews.append((filename, new_name))
        num += 1
    return previews


def apply_rename(category_dir: str, prefix: str, start_num: int) -> list:
    """执行成组命名，返回错误列表。"""
    errors = []
    previews = preview_rename(category_dir, prefix, start_num)
    for old_name, new_name in previews:
        old_path = os.path.join(category_dir, old_name)
        new_path = os.path.join(category_dir, new_name)
        if old_path == new_path:
            continue
        if os.path.exists(new_path):
            errors.append(f"目标已存在，跳过: {new_name}")
            continue
        try:
            os.rename(old_path, new_path)
        except Exception as e:
            errors.append(f"重命名失败 {old_name}: {str(e)}")
    return errors
