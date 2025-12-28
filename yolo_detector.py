from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image
import os
from config import Config

class OralHealthDetector:
    def __init__(self, model_path=None):
        """初始化YOLO检测器"""
        if model_path is None:
            model_path = Config.MODEL_PATH

        self.model_path = model_path
        self.model = None
        self.load_model()

    def load_model(self):
        """加载YOLO模型"""
        try:
            if os.path.exists(self.model_path):
                self.model = YOLO(self.model_path)
                print(f"成功加载模型: {self.model_path}")
            else:
                print(f"模型文件不存在: {self.model_path}")
                print("使用预训练模型 YOLOv8n")
                self.model = YOLO('yolov8n.pt')
        except Exception as e:
            print(f"加载模型时出错: {e}")
            print("使用预训练模型 YOLOv8n")
            self.model = YOLO('yolov8n.pt')

    def detect(self, image_path, save_path=None):
        """
        对图像进行检测
        返回: (检测结果, 结果图像路径, 置信度, 检测到的疾病)
        """
        try:
            results = self.model.predict(
                source=image_path,
                conf=Config.CONFIDENCE_THRESHOLD,
                save=False,
                imgsz=Config.IMAGE_SIZE
            )

            result = results[0]
            detected_classes = []
            max_confidence = 0.0
            main_disease = "正常"

            if len(result.boxes) > 0:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    confidence = float(box.conf[0])

                    if cls_id < len(Config.CLASS_NAMES_CN):
                        class_name = Config.CLASS_NAMES_CN[cls_id]
                        detected_classes.append({
                            'class': class_name,
                            'confidence': confidence
                        })

                        if confidence > max_confidence:
                            max_confidence = confidence
                            main_disease = class_name

            annotated_frame = result.plot()
            annotated_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_RGB2BGR)

            if save_path is None:
                save_path = os.path.join(Config.RESULTS_FOLDER,
                                        f"result_{os.path.basename(image_path)}")

            cv2.imwrite(save_path, annotated_frame)

            detection_summary = {
                'detected_objects': detected_classes,
                'main_disease': main_disease,
                'confidence': max_confidence,
                'total_detections': len(result.boxes)
            }

            return detection_summary, save_path, max_confidence, main_disease

        except Exception as e:
            print(f"检测时出错: {e}")
            return None, None, 0.0, "检测失败"

    def train_model(self, data_yaml, epochs=100):
        """
        训练YOLO模型
        data_yaml: 数据集配置文件路径
        epochs: 训练轮数
        """
        try:
            model = YOLO('yolov8n.pt')
            results = model.train(
                data=data_yaml,
                epochs=epochs,
                imgsz=Config.IMAGE_SIZE,
                batch=16,
                name='oral_health_model'
            )
            return results
        except Exception as e:
            print(f"训练模型时出错: {e}")
            return None

    def validate_model(self, data_yaml):
        """验证模型性能"""
        try:
            if self.model:
                metrics = self.model.val(data=data_yaml)
                return metrics
        except Exception as e:
            print(f"验证模型时出错: {e}")
            return None
