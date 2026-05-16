from PyQt5.QtWidgets import QMainWindow, QTabWidget, QApplication

from ui.launch_group_tab import LaunchGroupTab
from ui.organizer_tab import OrganizerTab


class MainWindow(QMainWindow):
    """应用主窗口，包含两个功能页签。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("桌面整理工具")
        self.setMinimumSize(900, 600)
        self._setup_ui()

    def _setup_ui(self):
        tabs = QTabWidget()
        tabs.addTab(LaunchGroupTab(), "一键启动组")
        tabs.addTab(OrganizerTab(), "桌面整理")
        self.setCentralWidget(tabs)
