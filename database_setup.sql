-- 口腔健康智能检测系统数据库
CREATE DATABASE IF NOT EXISTS oral_health_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE oral_health_system;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 检测记录表
CREATE TABLE IF NOT EXISTS detection_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    image_path VARCHAR(500) NOT NULL,
    detection_result TEXT,
    detection_type VARCHAR(50),
    confidence_score FLOAT,
    disease_detected VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 疾病类型表
CREATE TABLE IF NOT EXISTS disease_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    disease_name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    treatment_suggestion TEXT,
    prevention_tips TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入常见口腔疾病类型
INSERT INTO disease_types (disease_name, description, treatment_suggestion, prevention_tips) VALUES
('龋齿', '牙齿硬组织被破坏，形成蛀洞', '及时补牙，严重时需根管治疗', '定期刷牙，减少糖分摄入，定期检查'),
('牙龈炎', '牙龈组织的炎症', '专业洗牙，改善口腔卫生', '正确刷牙，使用牙线，定期洗牙'),
('牙周炎', '牙周组织的炎症，可导致牙齿松动', '深度清洁，可能需要手术治疗', '保持口腔卫生，戒烟，定期检查'),
('口腔溃疡', '口腔黏膜的溃疡性损伤', '使用口腔溃疡贴，保持口腔清洁', '避免辛辣食物，补充维生素，减少压力'),
('牙石', '牙齿表面的矿化沉积物', '专业洗牙去除', '定期刷牙，定期洗牙'),
('正常', '口腔健康状况良好', '继续保持良好的口腔卫生习惯', '每天刷牙两次，使用牙线，定期检查');

-- 创建默认管理员账户（密码: admin123）
INSERT INTO users (username, password, email) VALUES
('admin', 'admin123', 'admin@oral-health.com');
