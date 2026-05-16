import json
import os

from config import ensure_data_dir


def read_json(path: str, default=None):
    """读取 JSON 文件，若不存在则返回默认值。"""
    ensure_data_dir()
    if not os.path.exists(path):
        return default if default is not None else {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default if default is not None else {}


def write_json(path: str, data):
    """将数据写入 JSON 文件。"""
    ensure_data_dir()
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(temp_path, path)
