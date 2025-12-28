from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QFileDialog, QTextEdit,
                             QTabWidget, QTableWidget, QTableWidgetItem,
                             QLineEdit, QMessageBox, QGroupBox, QFrame,
                             QProgressBar, QSplitter)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QFont
import cv2
import os
from datetime import datetime
from config import Config
from database import Database
from yolo_detector import OralHealthDetector

class DetectionThread(QThread):
    """检测线程"""
    finished = pyqtSignal(dict, str, float, str)
    error = pyqtSignal(str)

    def __init__(self, detector, image_path):
        super().__init__()
        self.detector = detector
        self.image_path = image_path

    def run(self):
        try:
            result = self.detector.detect(self.image_path)
            self.finished.emit(*result)
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info
        self.db = Database()
        self.detector = OralHealthDetector()
        self.current_image_path = None
        self.current_result_path = None

        Config.init_folders()
        self.init_ui()

    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(f"口腔健康智能检测系统 - 欢迎 {self.user_info['username']}")
        self.setGeometry(100, 100, 1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        header = QLabel(f"👤 当前用户: {self.user_info['username']}")
        header.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                background-color: #2c3e50;
                color: white;
                border-radius: 5px;
            }
        """)
        main_layout.addWidget(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_detection_tab(), "🔍 智能检测")
        self.tabs.addTab(self.create_history_tab(), "📋 检测历史")
        self.tabs.addTab(self.create_stats_tab(), "📊 统计分析")
        self.tabs.addTab(self.create_disease_info_tab(), "💊 疾病信息")

        main_layout.addWidget(self.tabs)

        self.apply_styles()

    def create_detection_tab(self):
        """创建检测标签页"""
        tab = QWidget()
        layout = QHBoxLayout(tab)

        left_panel = QVBoxLayout()

        upload_btn = QPushButton("📁 上传图像")
        upload_btn.setMinimumHeight(50)
        upload_btn.clicked.connect(self.upload_image)
        left_panel.addWidget(upload_btn)

        detect_btn = QPushButton("🔍 开始检测")
        detect_btn.setMinimumHeight(50)
        detect_btn.clicked.connect(self.start_detection)
        left_panel.addWidget(detect_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        left_panel.addWidget(self.progress_bar)

        image_group = QGroupBox("原始图像")
        image_layout = QVBoxLayout()
        self.original_image_label = QLabel()
        self.original_image_label.setMinimumSize(400, 400)
        self.original_image_label.setAlignment(Qt.AlignCenter)
        self.original_image_label.setStyleSheet("border: 2px solid #ccc; background-color: #f0f0f0;")
        self.original_image_label.setText("请上传图像")
        image_layout.addWidget(self.original_image_label)
        image_group.setLayout(image_layout)
        left_panel.addWidget(image_group)

        left_panel.addStretch()
        layout.addLayout(left_panel)

        right_panel = QVBoxLayout()

        result_group = QGroupBox("检测结果")
        result_layout = QVBoxLayout()
        self.result_image_label = QLabel()
        self.result_image_label.setMinimumSize(400, 400)
        self.result_image_label.setAlignment(Qt.AlignCenter)
        self.result_image_label.setStyleSheet("border: 2px solid #ccc; background-color: #f0f0f0;")
        self.result_image_label.setText("检测结果将显示在这里")
        result_layout.addWidget(self.result_image_label)
        result_group.setLayout(result_layout)
        right_panel.addWidget(result_group)

        info_group = QGroupBox("检测详情")
        info_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMinimumHeight(200)
        info_layout.addWidget(self.result_text)
        info_group.setLayout(info_layout)
        right_panel.addWidget(info_group)

        save_btn = QPushButton("💾 保存检测记录")
        save_btn.setMinimumHeight(40)
        save_btn.clicked.connect(self.save_record)
        right_panel.addWidget(save_btn)

        layout.addLayout(right_panel)

        return tab

    def create_history_tab(self):
        """创建历史记录标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        refresh_btn = QPushButton("🔄 刷新记录")
        refresh_btn.clicked.connect(self.load_history)
        layout.addWidget(refresh_btn)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(['ID', '检测时间', '检测类型', '检测结果', '置信度', '操作'])
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.history_table)

        return tab

    def create_stats_tab(self):
        """创建统计分析标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        layout.addWidget(self.stats_text)

        refresh_stats_btn = QPushButton("🔄 刷新统计")
        refresh_stats_btn.clicked.connect(self.load_statistics)
        layout.addWidget(refresh_stats_btn)

        return tab

    def create_disease_info_tab(self):
        """创建疾病信息标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.disease_table = QTableWidget()
        self.disease_table.setColumnCount(4)
        self.disease_table.setHorizontalHeaderLabels(['疾病名称', '描述', '治疗建议', '预防建议'])
        self.disease_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.disease_table)

        self.load_disease_info()

        return tab

    def upload_image(self):
        """上传图像"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图像文件", "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:
            self.current_image_path = file_path
            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.original_image_label.setPixmap(scaled_pixmap)
            self.result_text.setText(f"已加载图像: {os.path.basename(file_path)}")

    def start_detection(self):
        """开始检测"""
        if not self.current_image_path:
            QMessageBox.warning(self, "警告", "请先上传图像！")
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.result_text.setText("正在检测中，请稍候...")

        self.detection_thread = DetectionThread(self.detector, self.current_image_path)
        self.detection_thread.finished.connect(self.on_detection_finished)
        self.detection_thread.error.connect(self.on_detection_error)
        self.detection_thread.start()

    def on_detection_finished(self, result_dict, result_path, confidence, main_disease):
        """检测完成"""
        self.progress_bar.setVisible(False)
        self.current_result_path = result_path

        pixmap = QPixmap(result_path)
        scaled_pixmap = pixmap.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.result_image_label.setPixmap(scaled_pixmap)

        result_text = f"""
检测完成！

主要检测结果: {main_disease}
置信度: {confidence:.2%}
检测到的对象数量: {result_dict['total_detections']}

详细信息:
"""

        for i, obj in enumerate(result_dict['detected_objects'], 1):
            result_text += f"\n{i}. {obj['class']} - 置信度: {obj['confidence']:.2%}"

        disease_info = self.db.get_disease_info(main_disease)
        if disease_info:
            result_text += f"""

📋 疾病说明:
{disease_info['description']}

💊 治疗建议:
{disease_info['treatment_suggestion']}

🛡️ 预防建议:
{disease_info['prevention_tips']}
"""

        self.result_text.setText(result_text)
        self.current_detection_result = {
            'result_dict': result_dict,
            'confidence': confidence,
            'main_disease': main_disease
        }

    def on_detection_error(self, error_msg):
        """检测出错"""
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "错误", f"检测时出错: {error_msg}")
        self.result_text.setText(f"检测失败: {error_msg}")

    def save_record(self):
        """保存检测记录"""
        if not hasattr(self, 'current_detection_result'):
            QMessageBox.warning(self, "警告", "没有可保存的检测结果！")
            return

        result = self.current_detection_result
        record_id = self.db.save_detection_record(
            user_id=self.user_info['id'],
            image_path=self.current_image_path,
            detection_result=str(result['result_dict']),
            detection_type='YOLO检测',
            confidence_score=result['confidence'],
            disease_detected=result['main_disease']
        )

        if record_id:
            QMessageBox.information(self, "成功", "检测记录已保存！")
            self.load_history()
        else:
            QMessageBox.critical(self, "错误", "保存记录失败！")

    def load_history(self):
        """加载历史记录"""
        records = self.db.get_user_records(self.user_info['id'])

        self.history_table.setRowCount(len(records))
        for i, record in enumerate(records):
            self.history_table.setItem(i, 0, QTableWidgetItem(str(record['id'])))
            self.history_table.setItem(i, 1, QTableWidgetItem(str(record['created_at'])))
            self.history_table.setItem(i, 2, QTableWidgetItem(record['detection_type']))
            self.history_table.setItem(i, 3, QTableWidgetItem(record['disease_detected']))
            self.history_table.setItem(i, 4, QTableWidgetItem(f"{record['confidence_score']:.2%}"))

            delete_btn = QPushButton("删除")
            delete_btn.clicked.connect(lambda checked, rid=record['id']: self.delete_record(rid))
            self.history_table.setCellWidget(i, 5, delete_btn)

        self.history_table.resizeColumnsToContents()

    def delete_record(self, record_id):
        """删除记录"""
        reply = QMessageBox.question(self, '确认', '确定要删除这条记录吗？',
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_record(record_id)
            self.load_history()
            QMessageBox.information(self, "成功", "记录已删除！")

    def load_statistics(self):
        """加载统计信息"""
        stats = self.db.get_detection_stats(self.user_info['id'])

        stats_text = "📊 个人检测统计\n\n"

        total = sum(s['count'] for s in stats if 'count' in s)
        stats_text += f"总检测次数: {total}\n\n"
        stats_text += "各类疾病检测次数:\n"
        stats_text += "-" * 50 + "\n"

        for stat in stats:
            if 'disease_detected' in stat:
                disease = stat['disease_detected']
                count = stat['count']
                percentage = (count / total * 100) if total > 0 else 0
                stats_text += f"{disease}: {count} 次 ({percentage:.1f}%)\n"

        self.stats_text.setText(stats_text)

    def load_disease_info(self):
        """加载疾病信息"""
        diseases = self.db.get_all_diseases()

        self.disease_table.setRowCount(len(diseases))
        for i, disease in enumerate(diseases):
            self.disease_table.setItem(i, 0, QTableWidgetItem(disease['disease_name']))
            self.disease_table.setItem(i, 1, QTableWidgetItem(disease['description']))
            self.disease_table.setItem(i, 2, QTableWidgetItem(disease['treatment_suggestion']))
            self.disease_table.setItem(i, 3, QTableWidgetItem(disease['prevention_tips']))

        self.disease_table.resizeColumnsToContents()

    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QTextEdit, QTableWidget {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #bdc3c7;
                color: #2c3e50;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
            }
        """)

    def closeEvent(self, event):
        """关闭窗口时断开数据库连接"""
        self.db.disconnect()
        event.accept()
