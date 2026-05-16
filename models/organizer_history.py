from dataclasses import dataclass, field
from typing import List


@dataclass
class MoveRecord:
    """单次文件移动记录。"""
    source: str
    target: str


@dataclass
class OrganizerHistory:
    """一次整理操作的完整历史，用于撤销。"""
    moves: List[MoveRecord] = field(default_factory=list)

    def add_move(self, source: str, target: str):
        self.moves.append(MoveRecord(source, target))

    def is_empty(self) -> bool:
        return len(self.moves) == 0

    def to_dict(self) -> dict:
        return {
            "moves": [{"source": m.source, "target": m.target} for m in self.moves]
        }

    @classmethod
    def from_dict(cls, data: dict) -> "OrganizerHistory":
        history = cls()
        for move in data.get("moves", []):
            history.add_move(move.get("source", ""), move.get("target", ""))
        return history
