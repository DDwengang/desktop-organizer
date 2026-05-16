from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QFileDialog, QComboBox, QHeaderView, QGroupBox,
    QFormLayout
)

from config import ITEM_TYPE_EXE, ITEM_TYPE_FILE, ITEM_TYPE_URL
from models.launch_group import LaunchGroup, LaunchItem
from services import launcher


class LaunchGroupTab(QWidget):
    """一键启动组管理页签。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_group_id = None
        self._setup_ui()
        self._refresh_group_list()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.addWidget(self._create_left_panel())
        main_layout.addWidget(self._create_right_panel(), stretch=2)

    def _create_left_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)

        layout.addWidget(QLabel("启动组列表"))

        self.group_list = QListWidget()
        self.group_list.itemClicked.connect(self._on_group_selected)
        layout.addWidget(self.group_list)

        btn_layout = QHBoxLayout()
        self.new_group_input = QLineEdit()
        self.new_group_input.setPlaceholderText("新组名称")
        btn_layout.addWidget(self.new_group_input)

        add_btn = QPushButton("添加组")
        add_btn.clicked.connect(self._add_group)
        btn_layout.addWidget(add_btn)
        layout.addLayout(btn_layout)

        del_btn = QPushButton("删除选中组")
        del_btn.clicked.connect(self._delete_group)
        layout.addWidget(del_btn)

        return panel

    def _create_right_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)

        self.group_title = QLabel("请选择一个启动组")
        self.group_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(self.group_title)

        layout.addWidget(QLabel("组内条目"))
        self.item_table = QTableWidget()
        self.item_table.setColumnCount(3)
        self.item_table.setHorizontalHeaderLabels(["名称", "类型", "路径"])
        self.item_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        layout.addWidget(self.item_table)

        layout.addWidget(self._create_add_item_box())

        launch_btn = QPushButton("一键启动")
        launch_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        launch_btn.clicked.connect(self._launch_current_group)
        layout.addWidget(launch_btn)

        return panel

    def _create_add_item_box(self) -> QGroupBox:
        box = QGroupBox("添加新条目")
        layout = QFormLayout(box)

        self.item_name_input = QLineEdit()
        self.item_name_input.setPlaceholderText("显示名称")
        layout.addRow("名称:", self.item_name_input)

        self.item_type_combo = QComboBox()
        self.item_type_combo.addItems(["可执行文件 (.exe)", "网址 (URL)", "本地文件"])
        self.item_type_combo.currentIndexChanged.connect(self._on_type_changed)
        layout.addRow("类型:", self.item_type_combo)

        path_layout = QHBoxLayout()
        self.item_path_input = QLineEdit()
        self.item_path_input.setPlaceholderText("路径或网址")
        path_layout.addWidget(self.item_path_input)

        self.browse_btn = QPushButton("浏览...")
        self.browse_btn.clicked.connect(self._browse_file)
        path_layout.addWidget(self.browse_btn)
        layout.addRow("路径:", path_layout)

        add_btn = QPushButton("添加到组")
        add_btn.clicked.connect(self._add_item)
        layout.addRow(add_btn)

        del_item_btn = QPushButton("删除选中条目")
        del_item_btn.clicked.connect(self._delete_selected_item)
        layout.addRow(del_item_btn)

        return box

    def _on_type_changed(self, index: int):
        placeholders = ["C:\\Program Files\\...", "https://example.com", "C:\\Users\\..."]
        self.item_path_input.setPlaceholderText(placeholders[index])

    def _browse_file(self):
        index = self.item_type_combo.currentIndex()
        if index == 0:
            path, _ = QFileDialog.getOpenFileName(self, "选择可执行文件", "", "可执行文件 (*.exe)")
        elif index == 2:
            path, _ = QFileDialog.getOpenFileName(self, "选择文件", "", "所有文件 (*.*)")
        else:
            return
        if path:
            self.item_path_input.setText(path)

    def _refresh_group_list(self):
        self.group_list.clear()
        groups = launcher.load_groups()
        for group in groups:
            item = QListWidgetItem(group.name)
            item.setData(Qt.UserRole, group.id)
            self.group_list.addItem(item)

    def _on_group_selected(self, item: QListWidgetItem):
        self.current_group_id = item.data(Qt.UserRole)
        groups = launcher.load_groups()
        group = next((g for g in groups if g.id == self.current_group_id), None)
        if group is None:
            return
        self.group_title.setText(f"组: {group.name}")
        self._refresh_item_table(group)

    def _refresh_item_table(self, group: LaunchGroup):
        self.item_table.setRowCount(0)
        for item in group.items:
            row = self.item_table.rowCount()
            self.item_table.insertRow(row)
            self.item_table.setItem(row, 0, QTableWidgetItem(item.name))
            type_label = {"exe": "可执行文件", "url": "网址", "file": "本地文件"}.get(item.item_type, item.item_type)
            self.item_table.setItem(row, 1, QTableWidgetItem(type_label))
            self.item_table.setItem(row, 2, QTableWidgetItem(item.path))

    def _add_group(self):
        name = self.new_group_input.text().strip()
        if not name:
            QMessageBox.warning(self, "输入错误", "请输入组名称")
            return
        launcher.add_group(name)
        self.new_group_input.clear()
        self._refresh_group_list()

    def _delete_group(self):
        item = self.group_list.currentItem()
        if item is None:
            QMessageBox.information(self, "提示", "请先选择一个组")
            return
        group_id = item.data(Qt.UserRole)
        reply = QMessageBox.question(self, "确认", "确定要删除该启动组吗？")
        if reply == QMessageBox.Yes:
            launcher.delete_group(group_id)
            self.current_group_id = None
            self.group_title.setText("请选择一个启动组")
            self.item_table.setRowCount(0)
            self._refresh_group_list()

    def _add_item(self):
        if self.current_group_id is None:
            QMessageBox.information(self, "提示", "请先选择一个启动组")
            return
        name = self.item_name_input.text().strip()
        path = self.item_path_input.text().strip()
        if not name or not path:
            QMessageBox.warning(self, "输入错误", "请输入名称和路径")
            return

        type_map = {0: ITEM_TYPE_EXE, 1: ITEM_TYPE_URL, 2: ITEM_TYPE_FILE}
        item_type = type_map.get(self.item_type_combo.currentIndex(), ITEM_TYPE_FILE)
        item = LaunchItem(name=name, item_type=item_type, path=path)
        launcher.add_item_to_group(self.current_group_id, item)

        self.item_name_input.clear()
        self.item_path_input.clear()
        groups = launcher.load_groups()
        group = next((g for g in groups if g.id == self.current_group_id), None)
        if group:
            self._refresh_item_table(group)

    def _delete_selected_item(self):
        if self.current_group_id is None:
            return
        row = self.item_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "提示", "请先选中要删除的条目")
            return
        groups = launcher.load_groups()
        group = next((g for g in groups if g.id == self.current_group_id), None)
        if group is None or row >= len(group.items):
            return
        item_id = group.items[row].id
        launcher.remove_item_from_group(self.current_group_id, item_id)
        refreshed = next((g for g in launcher.load_groups() if g.id == self.current_group_id), None)
        if refreshed:
            self._refresh_item_table(refreshed)

    def _launch_current_group(self):
        if self.current_group_id is None:
            QMessageBox.information(self, "提示", "请先选择一个启动组")
            return
        groups = launcher.load_groups()
        group = next((g for g in groups if g.id == self.current_group_id), None)
        if group is None or not group.items:
            QMessageBox.information(self, "提示", "该组没有条目")
            return
        errors = launcher.launch_group(group)
        if errors:
            QMessageBox.warning(self, "启动完成（部分失败）", "\n".join(errors))
        else:
            QMessageBox.information(self, "成功", "组内所有条目已启动")
