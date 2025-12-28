# 🦷 口腔健康智能检测系统

基于 YOLOv8、PyQt5 和 MySQL 的口腔健康智能检测系统

## 📋 系统要求

- Python 3.8 或更高版本
- MySQL 8.0 或更高版本
- PyCharm IDE (推荐)
- 显卡 (用于训练模型，推荐但非必需)

## 🚀 安装步骤

### 1. 安装 Python 依赖

在 PyCharm 终端或命令行中运行:

```bash
pip install -r requirements.txt
```

如果安装速度慢，可以使用国内镜像:

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 安装和配置 MySQL

1. 下载并安装 MySQL: https://dev.mysql.com/downloads/mysql/
2. 启动 MySQL 服务
3. 创建数据库和表:

```bash
# 登录 MySQL
mysql -u root -p

# 在 MySQL 中执行
source database_setup.sql
```

或者使用 MySQL Workbench 导入 `database_setup.sql` 文件

### 3. 配置数据库连接

编辑 `config.py` 文件，修改数据库配置:

```python
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '你的MySQL密码'  # 修改这里
DB_NAME = 'oral_health_system'
```

### 4. 准备数据集

#### 方法 1: 从 Roboflow 下载 (推荐)

1. 访问 https://universe.roboflow.com
2. 搜索 "dental diseases" 或 "oral health"
3. 选择一个数据集，下载 YOLOv8 格式
4. 解压到 `datasets/oral_health` 文件夹

#### 方法 2: 使用脚本自动准备

```bash
python dataset_downloader.py
```

这将创建数据集文件夹结构，然后按照提示下载数据集

#### 方法 3: 使用自定义数据集

如果您有自己的图像，可以使用 Roboflow 或 LabelImg 进行标注，然后使用:

```python
from dataset_downloader import DatasetDownloader

downloader = DatasetDownloader()
downloader.prepare_custom_dataset(
    images_folder='path/to/images',
    labels_folder='path/to/labels'
)
```

### 5. 训练模型 (可选)

如果您有数据集，可以训练自己的模型:

```bash
python train_model.py --mode train --epochs 100
```

训练完成后，将模型复制到 `models` 文件夹:

```bash
cp runs/detect/oral_health_model/weights/best.pt models/best.pt
```

### 6. 运行系统

```bash
python main.py
```

## 📖 使用说明

### 首次登录

- 默认管理员账号: `admin`
- 默认密码: `admin123`

### 主要功能

1. **智能检测**
   - 点击"上传图像"选择口腔图像
   - 点击"开始检测"进行智能分析
   - 查看检测结果和建议
   - 保存检测记录

2. **检测历史**
   - 查看所有历史检测记录
   - 删除不需要的记录

3. **统计分析**
   - 查看个人检测统计
   - 分析疾病分布情况

4. **疾病信息**
   - 浏览口腔疾病知识库
   - 了解治疗和预防建议

## 📁 项目结构

```
oral-health-detection/
├── main.py                 # 主程序入口
├── config.py              # 配置文件
├── database.py            # 数据库操作
├── database_setup.sql     # 数据库初始化脚本
├── login_window.py        # 登录窗口
├── main_window.py         # 主窗口
├── yolo_detector.py       # YOLO检测器
├── dataset_downloader.py  # 数据集下载器
├── train_model.py         # 模型训练脚本
├── requirements.txt       # Python依赖
├── README.md             # 说明文档
├── models/               # 模型文件夹
├── datasets/             # 数据集文件夹
├── uploads/              # 上传图像文件夹
└── results/              # 检测结果文件夹
```

## 🔧 常见问题

### 1. MySQL 连接失败

- 确保 MySQL 服务已启动
- 检查 `config.py` 中的数据库配置
- 确认 MySQL 用户权限

### 2. PyQt5 导入错误

```bash
pip uninstall PyQt5 PyQt5-sip
pip install PyQt5==5.15.9 PyQt5-sip==12.12.2
```

### 3. YOLO 模型加载失败

- 首次运行会自动下载 YOLOv8n 预训练模型
- 如果下载失败，手动下载: https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
- 放到项目根目录

### 4. 数据集问题

- 确保数据集文件夹结构正确
- 检查 `data.yaml` 文件路径
- 确保有训练图像和标注文件

## 📚 数据集推荐

1. **Roboflow Universe**
   - https://universe.roboflow.com
   - 搜索: dental, oral, teeth, caries

2. **Kaggle**
   - https://www.kaggle.com/datasets
   - 搜索: dental x-ray, oral disease

3. **医学图像数据库**
   - ISIC Archive: https://www.isic-archive.com
   - Grand Challenge: https://grand-challenge.org

## 🎯 系统功能

- ✅ 用户注册和登录
- ✅ 口腔图像上传
- ✅ YOLOv8 智能检测
- ✅ 检测结果可视化
- ✅ 疾病信息展示
- ✅ 检测历史记录
- ✅ 统计分析
- ✅ MySQL 数据持久化

## 🔒 安全说明

- 请修改默认管理员密码
- 不要将数据库密码硬编码在代码中
- 建议使用环境变量存储敏感信息

## 📝 许可证

本项目仅供学习和研究使用

## 👥 贡献

欢迎提交问题和改进建议

## 📧 联系方式

如有问题，请在 GitHub 上提交 Issue

---

**注意**: 本系统仅用于辅助检测，不能替代专业医生的诊断。如有口腔问题，请及时就医。
