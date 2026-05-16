import uuid

from config import ITEM_TYPE_EXE, ITEM_TYPE_FILE, ITEM_TYPE_URL


class LaunchItem:
    """启动组中的单个条目。"""

    def __init__(self, name: str, item_type: str, path: str, item_id: str = None):
        self.id = item_id or str(uuid.uuid4())
        self.name = name
        self.item_type = item_type
        self.path = path

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.item_type,
            "path": self.path,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "LaunchItem":
        return cls(
            item_id=data.get("id"),
            name=data.get("name", ""),
            item_type=data.get("type", ITEM_TYPE_FILE),
            path=data.get("path", ""),
        )


class LaunchGroup:
    """启动组，包含多个条目。"""

    def __init__(self, name: str, group_id: str = None, items: list = None):
        self.id = group_id or str(uuid.uuid4())
        self.name = name
        self.items = items if items is not None else []

    def add_item(self, item: LaunchItem):
        self.items.append(item)

    def remove_item(self, item_id: str):
        self.items = [i for i in self.items if i.id != item_id]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "items": [i.to_dict() for i in self.items],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "LaunchGroup":
        group = cls(
            group_id=data.get("id"),
            name=data.get("name", "未命名组"),
        )
        for item_data in data.get("items", []):
            group.add_item(LaunchItem.from_dict(item_data))
        return group
