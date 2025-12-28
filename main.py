import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from login_window import LoginWindow
from config import Config

def main():
    """主函数"""
    try:
        Config.init_folders()

        app = QApplication(sys.argv)
        app.setStyle('Fusion')

        window = LoginWindow()
        window.show()

        sys.exit(app.exec_())

    except Exception as e:
        print(f"程序启动失败: {e}")
        QMessageBox.critical(None, "错误", f"程序启动失败:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
