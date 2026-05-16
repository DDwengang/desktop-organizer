import os

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QComboBox,
    QGroupBox, QFormLayout, QHeaderView, QSpinBox
)

from config import DEFAULT_DESKTOP_PATH, ORGANIZE_FOLDER_NAME
from services import file_organizer
from services.file_monitor import FileMonitorThread


class OrganizerTab(QWidget):
    """桌面文件智能分类与成组命名页签。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.desktop_path = DEFAULT_DESKTOP_PATH
        self.monitor_thread = None
        self._setup_ui()
        self._refresh_file_list()
        self._start_monitor()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.addLayout(self._create_top_bar())
        main_layout.addWidget(self._create_file_table())
        main_layout.addWidget(self._create_rename_box())

    def _create_top_bar(self) -> QHBoxLayout:
        layout = QHBoxLayout()

        layout.addWidget(QLabel("桌面路径:"))
        self.path_input = QLineEdit(self.desktop_path)
        layout.addWidget(self.path_input, stretch=1)

        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self._browse_desktop)
        layout.addWidget(browse_btn)

        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self._refresh_file_list)
        layout.addWidget(refresh_btn)

        organize_btn = QPushButton("立即整理")
        organize_btn.setStyleSheet("font-weight: bold;")
        organize_btn.clicked.connect(self._organize)
        layout.addWidget(organize_btn)

        undo_btn = QPushButton("撤销上次整理")
        undo_btn.clicked.connect(self._undo)
        layout.addWidget(undo_btn)

        return layout

    def _create_file_table(self) -> QTableWidget:
        self.file_table = QTableWidget()
        self.file_table.setColumnCount(4)
        self.file_table.setHorizontalHeaderLabels(["文件名", "扩展名", "分类", "目标路径预览"])
        self.file_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.file_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        return self.file_table

    def _create_rename_box(self) -> QGroupBox:
        box = QGroupBox("成组命名")
        layout = QFormLayout(box)

        self.category_combo = QComboBox()
        self.category_combo.addItems(["文档", "图片", "代码", "压缩包", "可执行文件", "其他"])
        layout.addRow("选择分类:", self.category_combo)

        self.prefix_input = QLineEdit()
        self.prefix_input.setPlaceholderText("例如: 工作文档")
        layout.addRow("前缀:", self.prefix_input)

        self.start_num_spin = QSpinBox()
        self.start_num_spin.setRange(1, 9999)
        self.start_num_spin.setValue(1)
        layout.addRow("起始序号:", self.start_num_spin)

        btn_layout = QHBoxLayout()
        preview_btn = QPushButton("预览")
        preview_btn.clicked.connect(self._preview_rename)
        btn_layout.addWidget(preview_btn)

        apply_btn = QPushButton("确认重命名")
        apply_btn.setStyleSheet("font-weight: bold;")
        apply_btn.clicked.connect(self._apply_rename)
        btn_layout.addWidget(apply_btn)
        layout.addRow(btn_layout)

        self.preview_label = QLabel("")
        self.preview_label.setWordWrap(True)
        layout.addRow(self.preview_label)

        return box

    def _browse_desktop(self):
        path = QFileDialog.getExistingDirectory(self, "选择桌面文件夹", self.desktop_path)
        if path:
            self.desktop_path = path
            self.path_input.setText(path)
            self._restart_monitor()
            self._refresh_file_list()

    def _refresh_file_list(self):
        self.file_table.setRowCount(0)
        files = file_organizer.scan_desktop(self.desktop_path)
        organize_root = os.path.join(self.desktop_path, ORGANIZE_FOLDER_NAME)

        for path in files:
            filename = os.path.basename(path)
            ext = os.path.splitext(filename)[1].lower() or "(无)"
            category = file_organizer.get_category(filename)
            target = os.path.join(organize_root, category, filename)

            row = self.file_table.rowCount()
            self.file_table.insertRow(row)
            self.file_table.setItem(row, 0, QTableWidgetItem(filename))
            self.file_table.setItem(row, 1, QTableWidgetItem(ext))
            self.file_table.setItem(row, 2, QTableWidgetItem(category))
            self.file_table.setItem(row, 3, QTableWidgetItem(target))

    def _organize(self):
        history, errors = file_organizer.organize_desktop(self.desktop_path)
        moved_count = len(history.moves)
        self._refresh_file_list()

        msg = f"已整理 {moved_count} 个文件到 '{ORGANIZE_FOLDER_NAME}' 文件夹。"
        if errors:
            msg += "\n部分文件移动失败:\n" + "\n".join(errors)
            QMessageBox.warning(self, "整理完成", msg)
        else:
            QMessageBox.information(self, "整理完成", msg)

    def _undo(self):
        reply = QMessageBox.question(self, "确认", "确定要撤销上次的整理操作吗？")
        if reply != QMessageBox.Yes:
            return
        errors = file_organizer.undo_last_operation()
        self._refresh_file_list()
        if errors:
            QMessageBox.warning(self, "撤销结果", "部分文件撤销失败:\n" + "\n".join(errors))
        else:
            QMessageBox.information(self, "成功", "已撤销上次整理")

    def _preview_rename(self):
        category = self.category_combo.currentText()
        prefix = self.prefix_input.text().strip()
        if not prefix:
            QMessageBox.warning(self, "输入错误", "请输入前缀")
            return
        start_num = self.start_num_spin.value()
        category_dir = os.path.join(self.desktop_path, ORGANIZE_FOLDER_NAME, category)
        previews = file_organizer.preview_rename(category_dir, prefix, start_num)

        if not previews:
            self.preview_label.setText("该分类下没有文件")
            return
        lines = [f"{old}  →  {new}" for old, new in previews[:10]]
        text = "\n".join(lines)
        if len(previews) > 10:
            text += f"\n... 共 {len(previews)} 个文件"
        self.preview_label.setText(text)

    def _apply_rename(self):
        category = self.category_combo.currentText()
        prefix = self.prefix_input.text().strip()
        if not prefix:
            QMessageBox.warning(self, "输入错误", "请输入前缀")
            return
        start_num = self.start_num_spin.value()
        category_dir = os.path.join(self.desktop_path, ORGANIZE_FOLDER_NAME, category)
        errors = file_organizer.apply_rename(category_dir, prefix, start_num)
        self.preview_label.setText("")
        if errors:
            QMessageBox.warning(self, "重命名结果", "部分文件重命名失败:\n" + "\n".join(errors))
        else:
            QMessageBox.information(self, "成功", "成组命名已完成")

    def _start_monitor(self):
        if self.monitor_thread is not None:
            return
        if os.path.exists(self.desktop_path):
            self.monitor_thread = FileMonitorThread(self.desktop_path)
            self.monitor_thread.changed.connect(self._refresh_file_list)
            self.monitor_thread.start()

    def _restart_monitor(self):
        if self.monitor_thread is not None:
            self.monitor_thread.stop()
            self.monitor_thread = None
        self._start_monitor()

    def closeEvent(self, event):
        if self.monitor_thread is not None:
            self.monitor_thread.stop()
        event.accept()
