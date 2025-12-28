import mysql.connector
from mysql.connector import Error
from config import Config
import datetime

class Database:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        """连接到MySQL数据库"""
        try:
            self.connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
            if self.connection.is_connected():
                print("成功连接到MySQL数据库")
                return True
        except Error as e:
            print(f"连接数据库时出错: {e}")
            return False

    def disconnect(self):
        """断开数据库连接"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("数据库连接已关闭")

    def execute_query(self, query, params=None):
        """执行SQL查询"""
        cursor = self.connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"执行查询时出错: {e}")
            return None
        finally:
            cursor.close()

    def fetch_all(self, query, params=None):
        """获取所有查询结果"""
        cursor = self.connection.cursor(dictionary=True)
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"获取数据时出错: {e}")
            return []
        finally:
            cursor.close()

    def fetch_one(self, query, params=None):
        """获取单个查询结果"""
        cursor = self.connection.cursor(dictionary=True)
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchone()
        except Error as e:
            print(f"获取数据时出错: {e}")
            return None
        finally:
            cursor.close()

    # 用户相关操作
    def create_user(self, username, password, email=None, phone=None):
        """创建新用户"""
        query = "INSERT INTO users (username, password, email, phone) VALUES (%s, %s, %s, %s)"
        return self.execute_query(query, (username, password, email, phone))

    def get_user(self, username):
        """根据用户名获取用户信息"""
        query = "SELECT * FROM users WHERE username = %s"
        return self.fetch_one(query, (username,))

    def verify_user(self, username, password):
        """验证用户登录"""
        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        return self.fetch_one(query, (username, password))

    # 检测记录相关操作
    def save_detection_record(self, user_id, image_path, detection_result,
                             detection_type, confidence_score, disease_detected):
        """保存检测记录"""
        query = """
        INSERT INTO detection_records
        (user_id, image_path, detection_result, detection_type, confidence_score, disease_detected)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        return self.execute_query(query, (user_id, image_path, detection_result,
                                         detection_type, confidence_score, disease_detected))

    def get_user_records(self, user_id, limit=50):
        """获取用户的检测记录"""
        query = """
        SELECT * FROM detection_records
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT %s
        """
        return self.fetch_all(query, (user_id, limit))

    def get_all_records(self, limit=100):
        """获取所有检测记录"""
        query = """
        SELECT dr.*, u.username
        FROM detection_records dr
        LEFT JOIN users u ON dr.user_id = u.id
        ORDER BY dr.created_at DESC
        LIMIT %s
        """
        return self.fetch_all(query, (limit,))

    def delete_record(self, record_id):
        """删除检测记录"""
        query = "DELETE FROM detection_records WHERE id = %s"
        return self.execute_query(query, (record_id,))

    # 疾病类型相关操作
    def get_all_diseases(self):
        """获取所有疾病类型"""
        query = "SELECT * FROM disease_types ORDER BY id"
        return self.fetch_all(query)

    def get_disease_info(self, disease_name):
        """获取特定疾病信息"""
        query = "SELECT * FROM disease_types WHERE disease_name = %s"
        return self.fetch_one(query, (disease_name,))

    # 统计相关操作
    def get_detection_stats(self, user_id=None):
        """获取检测统计信息"""
        if user_id:
            query = """
            SELECT
                COUNT(*) as total_detections,
                COUNT(DISTINCT DATE(created_at)) as detection_days,
                disease_detected,
                COUNT(*) as count
            FROM detection_records
            WHERE user_id = %s
            GROUP BY disease_detected
            """
            return self.fetch_all(query, (user_id,))
        else:
            query = """
            SELECT
                COUNT(*) as total_detections,
                disease_detected,
                COUNT(*) as count
            FROM detection_records
            GROUP BY disease_detected
            """
            return self.fetch_all(query)
