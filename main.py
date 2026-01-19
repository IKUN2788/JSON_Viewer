import sys
import json
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QFileDialog
from PyQt5.QtCore import Qt


class JsonViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data = None
        self.current_path = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("JSON快速查看器")
        self.resize(800, 520)

        self.setStyleSheet(
            """
            QWidget {
                background-color: #f5f5f7;
                font-family: "Microsoft YaHei";
                font-size: 10pt;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 4px;
                padding: 6px 14px;
            }
            QPushButton:hover {
                background-color: #0a84ff;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
            QLineEdit, QTextEdit {
                background-color: #ffffff;
                border: 1px solid #d0d0d5;
                border-radius: 4px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 1px solid #0a84ff;
            }
            """
        )

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        main_layout.setContentsMargins(20, 18, 20, 18)
        main_layout.setSpacing(12)

        self.info_label = QLabel("JSON 快速查看器")
        self.info_label.setAlignment(Qt.AlignCenter)
        title_font = self.info_label.font()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self.info_label.setFont(title_font)
        main_layout.addWidget(self.info_label)

        subtitle = QLabel("拖入 JSON 文件到窗口，或点击右侧按钮选择文件")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #666666;")
        main_layout.addWidget(subtitle)

        file_layout = QHBoxLayout()
        self.file_label = QLabel("未选择文件")
        self.file_label.setMinimumWidth(300)
        self.file_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.file_label.setStyleSheet("color: #555555;")
        open_button = QPushButton("打开JSON")
        open_button.clicked.connect(self.open_file)
        file_layout.addWidget(self.file_label)
        file_layout.addWidget(open_button)
        main_layout.addLayout(file_layout)

        key_layout = QHBoxLayout()
        key_label = QLabel("KEY:")
        key_label.setStyleSheet("color: #333333;")
        self.key_edit = QLineEdit()
        self.key_edit.setPlaceholderText("例如: user.name 或 items.0.id")
        key_font = self.key_edit.font()
        key_font.setPointSize(10)
        self.key_edit.setFont(key_font)
        search_button = QPushButton("查询")
        search_button.clicked.connect(self.lookup_key)
        self.key_edit.returnPressed.connect(self.lookup_key)
        key_layout.addWidget(key_label)
        key_layout.addWidget(self.key_edit)
        key_layout.addWidget(search_button)
        main_layout.addLayout(key_layout)

        self.result_edit = QTextEdit()
        self.result_edit.setReadOnly(True)
        result_font = self.result_edit.font()
        result_font.setFamily("Consolas")
        result_font.setPointSize(10)
        self.result_edit.setFont(result_font)
        main_layout.addWidget(self.result_edit)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #2e7d32;")
        main_layout.addWidget(self.status_label)

        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                if path.lower().endswith(".json"):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith(".json"):
                self.load_json(path)
                break

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择 JSON 文件", "", "JSON Files (*.json);;All Files (*)")
        if path:
            self.load_json(path)

    def load_json(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
            self.current_path = path
            self.file_label.setText(path)
            self.status_label.setText("JSON 加载成功")
            self.result_edit.clear()
        except Exception as e:
            self.data = None
            self.current_path = None
            self.file_label.setText("未选择文件")
            self.status_label.setText("加载失败: {0}".format(e))
            self.result_edit.clear()

    def lookup_key(self):
        if self.data is None:
            self.status_label.setText("请先加载 JSON 文件")
            return

        key_path = self.key_edit.text().strip()
        if not key_path:
            self.status_label.setText("请输入 KEY")
            return

        try:
            value = self.get_value_by_path(self.data, key_path)
        except (KeyError, IndexError, TypeError):
            self.status_label.setText("未找到对应的值")
            self.result_edit.clear()
            return

        if isinstance(value, (dict, list)):
            text = json.dumps(value, ensure_ascii=False, indent=2)
        else:
            text = str(value)

        self.result_edit.setPlainText(text)
        self.status_label.setText("查询成功")

    def get_value_by_path(self, data, path):
        if not path:
            return data

        current = data
        parts = path.split(".")

        for part in parts:
            if isinstance(current, list) and part.isdigit():
                index = int(part)
                current = current[index]
            elif isinstance(current, dict):
                if part in current:
                    current = current[part]
                else:
                    raise KeyError(part)
            else:
                raise KeyError(part)

        return current


def main():
    app = QApplication(sys.argv)
    viewer = JsonViewer()
    viewer.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

