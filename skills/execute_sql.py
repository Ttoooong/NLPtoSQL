"""
SQL 执行 Skill - 支持 Trino 和 HANA
"""
import os
import sys
import logging
import trino
from trino import dbapi as trino_dbapi
from typing import Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from skills.base import BaseSkill


class ExecuteSQLSkill(BaseSkill):
    name = "execute_sql"
    description = "执行 SQL 查询 (支持 Trino 和 HANA)"
    
    def __init__(self):
        self._trino_conn = None
        self._hana_executor = None
        logger.info("ExecuteSQLSkill initialized (Trino + HANA)")
    
    def _get_trino_connection(self):
        if self._trino_conn is None:
            host = os.getenv("TRINO_HOST", "192.168.100.48")
            port = int(os.getenv("TRINO_PORT", "8080"))
            user = os.getenv("TRINO_USER", "admin")
            catalog = os.getenv("TRINO_CATALOG", "mes")
            schema = os.getenv("TRINO_SCHEMA", "mestest")
            
            logger.info(f"Creating Trino connection: {host}:{port}, catalog={catalog}, schema={schema}")
            self._trino_conn = trino_dbapi.connect(
                host=host,
                port=port,
                user=user,
                catalog=catalog,
                schema=schema,
            )
        return self._trino_conn
    
    def _get_hana_executor(self):
        if self._hana_executor is None:
            from datasource.hana_http_executor import get_hana_executor
            self._hana_executor = get_hana_executor()
        return self._hana_executor
    
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        sql = state.get("validated_sql", "")
        datasource = state.get("datasource", "trino")
        
        logger.info(f"=== ExecuteSQL: datasource={datasource}, sql={sql[:100] if sql else 'empty'} ===")
        
        if not sql:
            state["error"] = "No SQL to execute"
            return state
        
        if datasource == "hana":
            return self._execute_hana(sql, state)
        else:
            return self._execute_trino(sql, state)
    
    def _execute_trino(self, sql: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行 Trino SQL"""
        conn = None
        try:
            conn = self._get_trino_connection()
            cursor = conn.cursor()
            
            logger.info(f"Executing Trino SQL: {sql[:100]}...")
            cursor.execute(sql)
            
            if sql.strip().upper().startswith("SELECT"):
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                data = [dict(zip(columns, row)) for row in rows]
            else:
                data = []
                columns = []
                rows = []
            
            cursor.close()
            
            result = {
                "data": data,
                "columns": columns,
                "rows": rows,
                "row_count": len(data)
            }
            
            state["execution_result"] = result
            state["error"] = None
            logger.info(f"Trino query successful: {len(data)} rows")
            
        except Exception as e:
            logger.error(f"Trino SQL Error: {e}")
            state["execution_result"] = None
            state["error"] = str(e)
        
        return state
    
    def _execute_hana(self, sql: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行 HANA SQL (通过 HTTP API)"""
        try:
            hana_executor = self._get_hana_executor()
            
            logger.info(f"Executing HANA SQL via HTTP: {sql[:100]}...")
            result = hana_executor.execute(sql)
            
            state["execution_result"] = result
            state["error"] = None
            logger.info(f"HANA query successful: {result.get('row_count', 0)} rows")
            
        except Exception as e:
            logger.error(f"HANA SQL Error: {e}")
            state["execution_result"] = None
            state["error"] = str(e)
        
        return state


execute_sql_skill = ExecuteSQLSkill()
