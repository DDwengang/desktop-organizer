"""桌面整理工具启动测试脚本"""
import os
import sys
import tempfile
import shutil

# 设置 offscreen 平台用于无头环境测试
os.environ['QT_QPA_PLATFORM'] = 'offscreen'


def test_config():
    """测试配置加载"""
    import config
    assert os.path.exists(config.DEFAULT_DESKTOP_PATH)
    assert config.ORGANIZE_FOLDER_NAME == "桌面整理"
    assert config.CATEGORY_MAP[".docx"] == "文档"
    assert config.CATEGORY_MAP[".png"] == "图片"
    assert config.CATEGORY_MAP[".py"] == "代码"
    print("[PASS] config")


def test_models():
    """测试数据模型"""
    from models.launch_group import LaunchGroup, LaunchItem
    from models.organizer_history import OrganizerHistory, MoveRecord

    # LaunchGroup / LaunchItem
    g = LaunchGroup(name="测试组")
    item = LaunchItem(name="记事本", item_type="file", path="C:\\Windows\\notepad.exe")
    g.add_item(item)
    assert g.name == "测试组"
    assert len(g.items) == 1
    data = g.to_dict()
    assert data["name"] == "测试组"
    restored = LaunchGroup.from_dict(data)
    assert restored.name == "测试组"
    assert len(restored.items) == 1

    # OrganizerHistory
    h = OrganizerHistory()
    h.add_move("C:\\a.txt", "D:\\b.txt")
    assert not h.is_empty()
    data = h.to_dict()
    restored_h = OrganizerHistory.from_dict(data)
    assert len(restored_h.moves) == 1
    print("[PASS] models")


def test_json_store():
    """测试 JSON 存储"""
    from storage.json_store import read_json, write_json
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "test.json")
        write_json(path, {"key": "value", "list": [1, 2, 3]})
        data = read_json(path)
        assert data["key"] == "value"
        assert data["list"] == [1, 2, 3]
        assert read_json(os.path.join(d, "nonexistent.json"), default={}) == {}
    print("[PASS] json_store")


def test_file_organizer():
    """测试文件整理服务"""
    from services import file_organizer

    with tempfile.TemporaryDirectory() as desktop:
        # 创建测试文件
        open(os.path.join(desktop, "report.docx"), "w").close()
        open(os.path.join(desktop, "photo.png"), "w").close()
        open(os.path.join(desktop, "script.py"), "w").close()
        open(os.path.join(desktop, "archive.zip"), "w").close()
        open(os.path.join(desktop, "setup.exe"), "w").close()
        open(os.path.join(desktop, "readme.xyz"), "w").close()

        # 扫描
        files = file_organizer.scan_desktop(desktop)
        assert len(files) == 6

        # 分类
        classified = file_organizer.classify_files(files)
        assert "文档" in classified
        assert "图片" in classified
        assert "代码" in classified
        assert "压缩包" in classified
        assert "可执行文件" in classified
        assert "其他" in classified

        # 整理
        history, errors = file_organizer.organize_desktop(desktop)
        assert len(history.moves) == 6
        assert len(errors) == 0
        assert os.path.exists(os.path.join(desktop, "桌面整理", "文档", "report.docx"))
        assert os.path.exists(os.path.join(desktop, "桌面整理", "图片", "photo.png"))
        assert os.path.exists(os.path.join(desktop, "桌面整理", "代码", "script.py"))

        # 撤销
        errors = file_organizer.undo_last_operation()
        assert len(errors) == 0
        assert os.path.exists(os.path.join(desktop, "report.docx"))
        assert not os.path.exists(os.path.join(desktop, "桌面整理", "文档", "report.docx"))

        # 再次整理以便测试重命名
        file_organizer.organize_desktop(desktop)

        # 预览重命名
        previews = file_organizer.preview_rename(
            os.path.join(desktop, "桌面整理", "文档"), "工作文档", 1
        )
        assert len(previews) == 1
        assert previews[0][1] == "工作文档_001.docx"

        # 执行重命名
        errors = file_organizer.apply_rename(
            os.path.join(desktop, "桌面整理", "文档"), "工作文档", 1
        )
        assert len(errors) == 0
        assert os.path.exists(os.path.join(desktop, "桌面整理", "文档", "工作文档_001.docx"))

    print("[PASS] file_organizer")


def test_launcher():
    """测试启动组服务"""
    import tempfile
    from services import launcher
    from models.launch_group import LaunchGroup, LaunchItem

    # 临时覆盖数据文件
    import config
    original_path = config.LAUNCH_GROUPS_FILE
    with tempfile.TemporaryDirectory() as d:
        config.LAUNCH_GROUPS_FILE = os.path.join(d, "groups.json")
        config.ORGANIZER_HISTORY_FILE = os.path.join(d, "history.json")

        # 添加组
        g = launcher.add_group("工作工具")
        assert g.name == "工作工具"

        # 添加条目
        item = LaunchItem(name="记事本", item_type="file", path="C:\\Windows\\notepad.exe")
        launcher.add_item_to_group(g.id, item)

        groups = launcher.load_groups()
        assert len(groups) == 1
        assert len(groups[0].items) == 1

        # 删除条目
        launcher.remove_item_from_group(g.id, groups[0].items[0].id)
        groups = launcher.load_groups()
        assert len(groups[0].items) == 0

        # 删除组
        launcher.delete_group(g.id)
        assert len(launcher.load_groups()) == 0

        config.LAUNCH_GROUPS_FILE = original_path

    print("[PASS] launcher")


def test_gui():
    """测试 GUI 组件能否正常实例化"""
    from PyQt5.QtWidgets import QApplication
    from ui.main_window import MainWindow
    from ui.launch_group_tab import LaunchGroupTab
    from ui.organizer_tab import OrganizerTab

    app = QApplication.instance() or QApplication(sys.argv)

    window = MainWindow()
    assert window.width() >= 900
    assert window.height() >= 600

    tab1 = LaunchGroupTab()
    assert tab1 is not None

    tab2 = OrganizerTab()
    assert tab2 is not None
    tab2.closeEvent = lambda e: e.accept()  # 跳过监控线程关闭

    print("[PASS] gui")


def main():
    print("=" * 50)
    print("桌面整理工具 - 启动测试")
    print("=" * 50)
    tests = [
        test_config,
        test_models,
        test_json_store,
        test_file_organizer,
        test_launcher,
        test_gui,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"[FAIL] {test.__name__}: {e}")
    print("=" * 50)
    print(f"结果: {passed} 通过, {failed} 失败")
    print("=" * 50)
    return failed == 0


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)
