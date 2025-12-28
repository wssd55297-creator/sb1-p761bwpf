import os

class Config:
    # 数据库配置
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = 'your_password'  # 请修改为您的MySQL密码
    DB_NAME = 'oral_health_system'

    # YOLOv8 模型配置
    MODEL_PATH = 'models/best.pt'
    CONFIDENCE_THRESHOLD = 0.5

    # 图像配置
    IMAGE_SIZE = 640
    UPLOAD_FOLDER = 'uploads'
    RESULTS_FOLDER = 'results'

    # 数据集配置
    DATASET_PATH = 'datasets/oral_health'
    TRAIN_SPLIT = 0.8
    VAL_SPLIT = 0.1
    TEST_SPLIT = 0.1

    # 类别名称（根据实际数据集调整）
    CLASS_NAMES = ['caries', 'gingivitis', 'periodontitis', 'ulcer', 'calculus', 'normal']
    CLASS_NAMES_CN = ['龋齿', '牙龈炎', '牙周炎', '口腔溃疡', '牙石', '正常']

    @staticmethod
    def init_folders():
        """初始化必要的文件夹"""
        folders = [
            Config.UPLOAD_FOLDER,
            Config.RESULTS_FOLDER,
            'models',
            Config.DATASET_PATH
        ]
        for folder in folders:
            os.makedirs(folder, exist_ok=True)
