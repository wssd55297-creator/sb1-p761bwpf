from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QLineEdit, QMessageBox, QDialog,
                             QGroupBox, QFormLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database import Database

class RegisterDialog(QDialog):
    """注册对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = Database()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("用户注册")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout(self)

        form_group = QGroupBox("注册信息")
        form_layout = QFormLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        form_layout.addRow("用户名:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码")
        form_layout.addRow("密码:", self.password_input)

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setPlaceholderText("请再次输入密码")
        form_layout.addRow("确认密码:", self.confirm_password_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("请输入邮箱(可选)")
        form_layout.addRow("邮箱:", self.email_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("请输入手机号(可选)")
        form_layout.addRow("手机号:", self.phone_input)

        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        register_btn = QPushButton("注册")
        register_btn.clicked.connect(self.register)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(register_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.apply_styles()

    def register(self):
        """处理注册"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        if len(username) < 3:
            QMessageBox.warning(self, "警告", "用户名至少需要3个字符！")
            return

        if len(password) < 6:
            QMessageBox.warning(self, "警告", "密码至少需要6个字符！")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "警告", "两次输入的密码不一致！")
            return

        existing_user = self.db.get_user(username)
        if existing_user:
            QMessageBox.warning(self, "警告", "用户名已存在！")
            return

        user_id = self.db.create_user(username, password, email if email else None,
                                      phone if phone else None)

        if user_id:
            QMessageBox.information(self, "成功", "注册成功！请登录。")
            self.accept()
        else:
            QMessageBox.critical(self, "错误", "注册失败，请重试！")

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #ecf0f1;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)

class LoginWindow(QWidget):
    """登录窗口"""
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("口腔健康智能检测系统 - 登录")
        self.setFixedSize(500, 400)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("🦷 口腔健康智能检测系统")
        title.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)

        subtitle = QLabel("基于 YOLOv8 的智能检测")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle_font = QFont()
        subtitle_font.setPointSize(12)
        subtitle.setFont(subtitle_font)
        main_layout.addWidget(subtitle)

        main_layout.addSpacing(20)

        form_group = QGroupBox("用户登录")
        form_layout = QFormLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setMinimumHeight(35)
        form_layout.addRow("用户名:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setMinimumHeight(35)
        self.password_input.returnPressed.connect(self.login)
        form_layout.addRow("密码:", self.password_input)

        form_group.setLayout(form_layout)
        main_layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        login_btn = QPushButton("登录")
        login_btn.setMinimumHeight(40)
        login_btn.clicked.connect(self.login)

        register_btn = QPushButton("注册")
        register_btn.setMinimumHeight(40)
        register_btn.clicked.connect(self.show_register)

        btn_layout.addWidget(login_btn)
        btn_layout.addWidget(register_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addStretch()

        footer = QLabel("提示: 默认账号 admin / admin123")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        main_layout.addWidget(footer)

        self.apply_styles()

    def login(self):
        """处理登录"""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        user = self.db.verify_user(username, password)

        if user:
            from main_window import MainWindow
            self.main_window = MainWindow(user)
            self.main_window.show()
            self.close()
        else:
            QMessageBox.critical(self, "错误", "用户名或密码错误！")

    def show_register(self):
        """显示注册对话框"""
        dialog = RegisterDialog(self)
        dialog.exec_()

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #ecf0f1;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                font-size: 15px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)

    def closeEvent(self, event):
        """关闭窗口时断开数据库连接"""
        self.db.disconnect()
        event.accept()
