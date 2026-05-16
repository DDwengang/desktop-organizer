from PyQt5.QtCore import QThread, pyqtSignal
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class DesktopEventHandler(FileSystemEventHandler):
    """监听桌面文件变化的事件处理器。"""

    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def on_any_event(self, event):
        # 任何增删改事件都触发刷新
        if self.callback:
            self.callback()


class FileMonitorThread(QThread):
    """在独立线程中运行文件监控，避免阻塞 UI。"""

    changed = pyqtSignal()

    def __init__(self, watch_path: str, parent=None):
        super().__init__(parent)
        self.watch_path = watch_path
        self.observer = None
        self._running = True

    def run(self):
        self.observer = Observer()
        handler = DesktopEventHandler(self._on_change)
        self.observer.schedule(handler, self.watch_path, recursive=False)
        self.observer.start()
        while self._running:
            self.msleep(500)
        self.observer.stop()
        self.observer.join()

    def _on_change(self):
        self.changed.emit()

    def stop(self):
        self._running = False
        self.wait(2000)
