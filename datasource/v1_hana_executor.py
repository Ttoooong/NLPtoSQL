"""
SAP HANA 数据库执行器
使用 HTTP API 执行 HANA 查询
"""

import os
import yaml
import requests
from typing import List, Dict, Any, Optional


class HanaError(Exception):
    """HANA 执行异常"""
    pass


class HanaExecutor:
    """SAP HANA HTTP API 执行器"""
    
    def __init__(self, config_path: str = "config/database.yaml"):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(project_root, "config", "database.yaml")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        hana_config = config.get('hana', {})
        
        self.api_url = hana_config.get('api_url', 'http://192.168.100.15:18082/dynamicSql/executeQuery')
    
    def run_query(self, sql: str) -> List[Dict[str, Any]]:
        """
        通过 HTTP API 执行 SELECT 查询
        """
        try:
            encoded_sql = requests.utils.quote(sql)
            url = f"{self.api_url}?sql={encoded_sql}"
            
            headers = {
                'User-Agent': 'Apifox/1.0.0',
                'Accept': '*/*',
                'Host': '192.168.100.15:18082',
                'Connection': 'keep-alive'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                if 'result' in data:
                    return data['result']
                elif 'data' in data:
                    return data['data']
                else:
                    return [data] if data else []
            else:
                return []
                
        except requests.exceptions.RequestException as e:
            raise HanaError(f"HTTP request failed: {str(e)}")
        except Exception as e:
            raise HanaError(f"Query execution failed: {str(e)}")
    
    def test_connection(self) -> bool:
        """测试 HANA 连接"""
        try:
            test_sql = "SELECT 1 AS test"
            self.run_query(test_sql)
            return True
        except Exception:
            return False
