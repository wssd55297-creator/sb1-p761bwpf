import os
import requests
from pathlib import Path
import zipfile
import shutil
from config import Config

class DatasetDownloader:
    """
    数据集下载器
    从公开数据集网站下载口腔健康相关数据集
    """

    # Roboflow公开的口腔健康数据集
    DATASET_URLS = {
        'roboflow_dental': 'https://universe.roboflow.com/dental-health/dental-diseases/dataset/1',
        'kaggle_oral': 'kaggle datasets download -d [dental-dataset-id]',
    }

    def __init__(self):
        Config.init_folders()

    def download_sample_dataset(self):
        """
        下载示例数据集
        注意: 这是一个示例函数，实际使用时需要：
        1. 注册 Roboflow 账号: https://roboflow.com
        2. 获取 API Key
        3. 使用 roboflow 库下载数据集
        """
        print("=" * 60)
        print("口腔健康数据集下载指南")
        print("=" * 60)
        print("\n推荐数据源:")
        print("\n1. Roboflow (推荐)")
        print("   网址: https://universe.roboflow.com")
        print("   搜索: 'dental diseases' 或 'oral health'")
        print("   步骤:")
        print("   - 注册账号")
        print("   - 搜索口腔相关数据集")
        print("   - 选择 YOLOv8 格式下载")
        print("   - 解压到 datasets/oral_health 文件夹")

        print("\n2. Kaggle")
        print("   网址: https://www.kaggle.com/datasets")
        print("   搜索: 'dental x-ray' 或 'oral disease'")
        print("   步骤:")
        print("   - 下载数据集")
        print("   - 使用标注工具(如Roboflow)转换为YOLO格式")

        print("\n3. 公开医学图像数据库")
        print("   - ISIC Archive: https://www.isic-archive.com")
        print("   - NIH Clinical Center: https://nihcc.app.box.com")

        print("\n" + "=" * 60)
        print("使用 Roboflow 下载示例 (需要安装 roboflow 库):")
        print("=" * 60)
        print("""
from roboflow import Roboflow

# 初始化 Roboflow
rf = Roboflow(api_key="YOUR_API_KEY")

# 获取项目和版本
project = rf.workspace("workspace-name").project("project-name")
dataset = project.version(1).download("yolov8")

# 数据集会自动下载到当前目录
        """)

        self.create_sample_dataset_structure()

    def create_sample_dataset_structure(self):
        """创建数据集文件夹结构"""
        dataset_path = Path(Config.DATASET_PATH)

        folders = [
            'train/images',
            'train/labels',
            'valid/images',
            'valid/labels',
            'test/images',
            'test/labels'
        ]

        for folder in folders:
            (dataset_path / folder).mkdir(parents=True, exist_ok=True)

        self.create_data_yaml()
        print(f"\n已创建数据集文件夹结构: {dataset_path}")

    def create_data_yaml(self):
        """创建YOLO数据集配置文件"""
        yaml_content = f"""# 口腔健康检测数据集配置
path: {os.path.abspath(Config.DATASET_PATH)}
train: train/images
val: valid/images
test: test/images

# 类别数量
nc: {len(Config.CLASS_NAMES)}

# 类别名称
names: {Config.CLASS_NAMES}
"""

        yaml_path = os.path.join(Config.DATASET_PATH, 'data.yaml')
        with open(yaml_path, 'w', encoding='utf-8') as f:
            f.write(yaml_content)

        print(f"已创建数据集配置文件: {yaml_path}")
        return yaml_path

    def download_from_roboflow(self, api_key, workspace, project, version=1):
        """
        从Roboflow下载数据集
        需要先安装: pip install roboflow
        """
        try:
            from roboflow import Roboflow

            rf = Roboflow(api_key=api_key)
            project_obj = rf.workspace(workspace).project(project)
            dataset = project_obj.version(version).download("yolov8",
                                                           location=Config.DATASET_PATH)

            print(f"成功下载数据集到: {Config.DATASET_PATH}")
            return True
        except ImportError:
            print("请先安装 roboflow 库: pip install roboflow")
            return False
        except Exception as e:
            print(f"下载数据集时出错: {e}")
            return False

    def prepare_custom_dataset(self, images_folder, labels_folder=None):
        """
        准备自定义数据集
        images_folder: 包含图像的文件夹
        labels_folder: 包含YOLO格式标注的文件夹(可选)
        """
        print("准备自定义数据集...")

        import random
        from shutil import copy2

        dataset_path = Path(Config.DATASET_PATH)
        images = list(Path(images_folder).glob('*.jpg')) + \
                list(Path(images_folder).glob('*.png')) + \
                list(Path(images_folder).glob('*.jpeg'))

        if len(images) == 0:
            print(f"在 {images_folder} 中未找到图像文件")
            return False

        random.shuffle(images)

        train_split = int(len(images) * Config.TRAIN_SPLIT)
        val_split = int(len(images) * Config.VAL_SPLIT)

        train_images = images[:train_split]
        val_images = images[train_split:train_split + val_split]
        test_images = images[train_split + val_split:]

        for split_name, split_images in [('train', train_images),
                                         ('valid', val_images),
                                         ('test', test_images)]:
            for img_path in split_images:
                dest_img = dataset_path / split_name / 'images' / img_path.name
                copy2(img_path, dest_img)

                if labels_folder:
                    label_path = Path(labels_folder) / f"{img_path.stem}.txt"
                    if label_path.exists():
                        dest_label = dataset_path / split_name / 'labels' / f"{img_path.stem}.txt"
                        copy2(label_path, dest_label)

        print(f"数据集准备完成:")
        print(f"  训练集: {len(train_images)} 张")
        print(f"  验证集: {len(val_images)} 张")
        print(f"  测试集: {len(test_images)} 张")

        return True

if __name__ == "__main__":
    downloader = DatasetDownloader()
    downloader.download_sample_dataset()
