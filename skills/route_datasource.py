"""
数据源路由 Skill
"""
import re
from typing import Dict, Any
from skills.base import BaseSkill


class RouteDatasourceSkill(BaseSkill):
    """数据源路由 Skill"""
    
    name = "route_datasource"
    description = "根据 SQL 表名自动路由到正确的数据源"
    
    # SAP 表前缀列表 - 匹配时路由到 HANA
    SAP_TABLE_PREFIXES = [
        "MARA", "VBAK", "VBAP", "BKPF", "BSEG", "EKKO", "EKPO",
        "LFA1", "KNA1", "MAKT", "T001", "T001W", "T003T",
        "MSEG", "MKOL", "KOMB", "VBRK", "VBRP"
    ]
    
    # SAP 关键词 - 用户查询包含这些词时路由到 HANA
    SAP_KEYWORDS = ["sap", "hana", "sales order", "销售订单", "物料主数据", "客户主数据", "供应商"]
    
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """路由数据源"""
        sql = state.get("validated_sql", "")
        user_query = state.get("user_query", "")
        
        # 提取 SQL 中的表名
        tables = self._extract_tables(sql)
        
        # 判断是否 SAP 表查询
        if self._is_sap_query(tables):
            state["datasource"] = "hana"
        # 也检查用户查询是否包含 SAP 关键词
        elif self._contains_sap_keywords(user_query):
            state["datasource"] = "hana"
        else:
            state["datasource"] = "trino"
        
        return state
    
    def _contains_sap_keywords(self, query: str) -> bool:
        """检查用户查询是否包含 SAP 关键词"""
        if not query:
            return False
        query_lower = query.lower()
        for keyword in self.SAP_KEYWORDS:
            if keyword.lower() in query_lower:
                return True
        return False
    
    def _extract_tables(self, sql: str) -> list:
        """从 SQL 中提取表名"""
        # 简单实现：匹配 FROM 和 JOIN 后的表名
        pattern = r'(?:FROM|JOIN)\s+(\w+)'
        matches = re.findall(pattern, sql, re.IGNORECASE)
        return [m.upper() for m in matches]
    
    def _is_sap_query(self, tables: list) -> bool:
        """判断是否 SAP 表查询"""
        for table in tables:
            for prefix in self.SAP_TABLE_PREFIXES:
                if table.startswith(prefix):
                    return True
        return False


# 实例
route_datasource_skill = RouteDatasourceSkill()
