from yolo_detector import OralHealthDetector
from config import Config
import os

def train_yolo_model():
    """
    训练YOLO模型
    确保已经准备好数据集在 datasets/oral_health 文件夹中
    """
    print("=" * 60)
    print("开始训练 YOLOv8 模型")
    print("=" * 60)

    data_yaml = os.path.join(Config.DATASET_PATH, 'data.yaml')

    if not os.path.exists(data_yaml):
        print(f"错误: 数据集配置文件不存在: {data_yaml}")
        print("请先运行 dataset_downloader.py 准备数据集")
        return

    train_images = os.path.join(Config.DATASET_PATH, 'train/images')
    if not os.path.exists(train_images) or len(os.listdir(train_images)) == 0:
        print(f"错误: 训练图像文件夹为空: {train_images}")
        print("请先准备训练数据")
        return

    print(f"数据集配置文件: {data_yaml}")
    print(f"开始训练...")

    detector = OralHealthDetector()

    results = detector.train_model(
        data_yaml=data_yaml,
        epochs=100
    )

    if results:
        print("\n" + "=" * 60)
        print("训练完成！")
        print("=" * 60)
        print(f"模型保存在: runs/detect/oral_health_model/weights/best.pt")
        print("请将训练好的模型复制到 models/best.pt")
        print("\n使用以下命令复制模型:")
        print("cp runs/detect/oral_health_model/weights/best.pt models/best.pt")
    else:
        print("训练失败！")

def validate_model():
    """验证模型性能"""
    print("=" * 60)
    print("验证模型性能")
    print("=" * 60)

    data_yaml = os.path.join(Config.DATASET_PATH, 'data.yaml')

    if not os.path.exists(Config.MODEL_PATH):
        print(f"错误: 模型文件不存在: {Config.MODEL_PATH}")
        return

    detector = OralHealthDetector()
    metrics = detector.validate_model(data_yaml)

    if metrics:
        print("\n验证完成！")
        print(f"mAP50: {metrics.box.map50:.4f}")
        print(f"mAP50-95: {metrics.box.map:.4f}")
    else:
        print("验证失败！")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='训练和验证YOLO模型')
    parser.add_argument('--mode', type=str, default='train',
                       choices=['train', 'validate'],
                       help='运行模式: train(训练) 或 validate(验证)')
    parser.add_argument('--epochs', type=int, default=100,
                       help='训练轮数')

    args = parser.parse_args()

    Config.init_folders()

    if args.mode == 'train':
        train_yolo_model()
    else:
        validate_model()
