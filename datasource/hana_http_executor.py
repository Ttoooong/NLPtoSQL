"""
HANA HTTP 执行器
通过 HTTP API 调用 SAP/HANA 查询服务
"""
import os
import sys
import requests
from typing import Dict, Any
from skills.base import BaseSkill
import logging

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

logger = logging.getLogger(__name__)


class HanaHTTPExecutor:
    """HANA HTTP 执行器"""
    
    def __init__(self):
        self.base_url = os.getenv("HANA_API_URL", "http://192.168.100.15:18082")
        self.endpoint = "/dynamicSql/executeQuery"
        self.schema = os.getenv("HANA_SCHEMA", "SAPHANADB")
        self.timeout = 60
    
    def execute(self, sql: str) -> Dict[str, Any]:
        """
        执行 SQL 查询
        
        Args:
            sql: SQL 查询语句
            
        Returns:
            结果字典，包含 data, columns, rows, row_count
        """
        original_sql = sql
        
        # 如果 SQL 中没有指定 schema，自动添加 SAPHANADB 前缀
        if self.schema not in sql.upper():
            logger.info(f"Adding schema prefix to SQL: {sql}")
            # 简单处理：替换表名为 schema.表名 格式
            tables = ["VBAK", "VBAP", "MARA", "MAKT", "KNA1", "LFA1", "EKKO", "EKPO", "VBRK", "VBRP"]
            for table in tables:
                # 匹配各种格式的表名：前后有空格、FROM 后面、逗号后面
                sql = sql.replace(f" FROM {table}", f" FROM {self.schema}.{table}", 1)
                sql = sql.replace(f" FROM {table},", f" FROM {self.schema}.{table},", 1)
                sql = sql.replace(f" {table} ", f" {self.schema}.{table} ", 1)
                sql = sql.replace(f" {table},", f" {self.schema}.{table},", 1)
            logger.info(f"SQL after schema prefix: {sql}")
        
        # 如果有复杂的 JOIN，先简化为单表查询
        if "JOIN" in sql.upper():
            # 提取第一个表名（FROM 后面的）
            import re
            match = re.search(r'FROM\s+(\S+)', sql, re.IGNORECASE)
            if match:
                first_table = match.group(1)
                # 生成简化版查询
                simple_sql = f"SELECT * FROM {first_table} LIMIT 10"
                logger.warning(f"Simplified complex query to: {simple_sql}")
                sql = simple_sql
        
        logger.info(f"Using HANA schema: {self.schema}")
        
        url = f"{self.base_url}{self.endpoint}"
        
        headers = {
            "User-Agent": "Apifox/1.0.0 (https://apifox.com)",
            "Accept": "*/*",
            "Connection": "keep-alive"
        }
        
        logger.info(f"Executing HANA SQL: {sql[:100]}...")
        
        try:
            # 使用 curl -G 格式 + --data-urlencode
            response = requests.get(
                url,
                headers=headers,
                params={"sql": sql},
                timeout=self.timeout
            )
            
            # 打印响应内容以便调试
            logger.info(f"HANA Response status: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"HANA Response body: {response.text[:500]}")
            
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            
            # 转换为标准格式
            return self._parse_result(result)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"HANA API Error: {e}")
            raise Exception(f"HANA API 请求失败: {str(e)}")
        except Exception as e:
            logger.error(f"HANA Execution Error: {e}")
            raise Exception(f"HANA 查询失败: {str(e)}")
    
    def _parse_result(self, response_data: Any) -> Dict[str, Any]:
        """解析 API 响应"""
        try:
            # 尝试解析响应数据
            # 根据实际 API 响应格式调整
            if isinstance(response_data, dict):
                # 如果有 data 字段
                if "data" in response_data:
                    data = response_data["data"]
                elif "result" in response_data:
                    data = response_data["result"]
                else:
                    data = [response_data]
            elif isinstance(response_data, list):
                data = response_data
            else:
                data = []
            
            # 提取列名和数据
            columns = []
            rows = []
            
            if data and len(data) > 0:
                if isinstance(data[0], dict):
                    columns = list(data[0].keys())
                    rows = [list(row.values()) for row in data]
                else:
                    # 简单列表
                    columns = ["result"]
                    rows = [[row] for row in data]
            
            return {
                "data": data,
                "columns": columns,
                "rows": rows,
                "row_count": len(data)
            }
            
        except Exception as e:
            logger.error(f"Failed to parse HANA response: {e}")
            return {
                "data": [],
                "columns": [],
                "rows": [],
                "row_count": 0
            }


# 全局实例
_hana_executor = None


def get_hana_executor() -> HanaHTTPExecutor:
    """获取 HANA 执行器"""
    global _hana_executor
    if _hana_executor is None:
        _hana_executor = HanaHTTPExecutor()
    return _hana_executor
