import os

# 桌面路径（默认当前用户桌面）
DEFAULT_DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")

# 整理后文件存放的根文件夹名称
ORGANIZE_FOLDER_NAME = "桌面整理"

# 文件扩展名 → 分类名称映射
CATEGORY_MAP = {
    # 文档
    ".doc": "文档",
    ".docx": "文档",
    ".txt": "文档",
    ".pdf": "文档",
    ".xls": "文档",
    ".xlsx": "文档",
    ".ppt": "文档",
    ".pptx": "文档",
    ".csv": "文档",
    ".md": "文档",
    # 图片
    ".jpg": "图片",
    ".jpeg": "图片",
    ".png": "图片",
    ".gif": "图片",
    ".bmp": "图片",
    ".svg": "图片",
    ".webp": "图片",
    # 代码
    ".py": "代码",
    ".js": "代码",
    ".html": "代码",
    ".css": "代码",
    ".java": "代码",
    ".cpp": "代码",
    ".c": "代码",
    ".h": "代码",
    ".hpp": "代码",
    ".cs": "代码",
    ".go": "代码",
    ".rs": "代码",
    ".ts": "代码",
    ".jsx": "代码",
    ".tsx": "代码",
    ".php": "代码",
    ".rb": "代码",
    ".swift": "代码",
    ".kt": "代码",
    ".sql": "代码",
    ".json": "代码",
    ".xml": "代码",
    ".yaml": "代码",
    ".yml": "代码",
    # 压缩包
    ".zip": "压缩包",
    ".rar": "压缩包",
    ".7z": "压缩包",
    ".tar": "压缩包",
    ".gz": "压缩包",
    ".tgz": "压缩包",
    ".bz2": "压缩包",
    # 可执行文件
    ".exe": "可执行文件",
    ".msi": "可执行文件",
    ".bat": "可执行文件",
    ".cmd": "可执行文件",
}

# 数据存储目录
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LAUNCH_GROUPS_FILE = os.path.join(DATA_DIR, "launch_groups.json")
ORGANIZER_HISTORY_FILE = os.path.join(DATA_DIR, "organizer_history.json")

# 启动组支持的条目类型
ITEM_TYPE_EXE = "exe"
ITEM_TYPE_URL = "url"
ITEM_TYPE_FILE = "file"

# 确保数据目录存在
def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
