"""
SQL 生成 Prompt (支持 Query Plan)
"""
from typing import List, Dict


def build_generate_sql_prompt(
    user_query: str = "",
    schema_context: str = "",
    conversation_history: List[Dict] = None,
    query_plan: dict = None
) -> str:
    """
    构建 SQL 生成 prompt
    
    Args:
        user_query: 用户查询
        schema_context: Schema 上下文
        conversation_history: 对话历史
        query_plan: Query Plan (可选)
        
    Returns:
        prompt 字符串
    """
    import json
    
    history_text = ""
    if conversation_history:
        history_text = "\n\n对话历史:\n"
        for msg in conversation_history[-4:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_text += f"{role}: {content}\n"
    
    # 如果有 Query Plan，优先使用
    if query_plan and query_plan.get("tables"):
        plan_str = json.dumps(query_plan, ensure_ascii=False, indent=2)
        prompt = f"""你是一个专业SQL数据分析师。

已知表结构：
{schema_context}

Query Plan (查询计划)：
{plan_str}

规则：
1. 根据 Query Plan 生成 SQL
2. 只允许生成 SELECT 查询
3. 禁止 DROP、DELETE、UPDATE、INSERT、ALTER、TRUNCATE
4. 字段名和别名只能用英文
5. 只返回SQL语句，不要任何解释
6. **重要**：表名直接使用，不需要加 schema 前缀
7. **重要**：查询 SAP/HANA 表结构时，使用以下方式：
   - 查询表有哪些列：SELECT * FROM TABLE_COLUMNS WHERE TABLE_NAME='表名'
   - 例如查询 VBAK 表结构：SELECT COLUMN_NAME, DATA_TYPE_NAME FROM TABLE_COLUMNS WHERE TABLE_NAME='VBAK'
   - 例如查询 MARA 表结构：SELECT COLUMN_NAME, DATA_TYPE_NAME FROM TABLE_COLUMNS WHERE TABLE_NAME='MARA'

用户问题：{user_query}

只返回SQL。"""
    else:
        # 传统方式：直接根据用户问题生成
        prompt = f"""你是一个专业SQL数据分析师。

已知表结构：
{schema_context}
{history_text}

规则：
1. 只允许生成 SELECT 查询
2. 禁止 DROP、DELETE、UPDATE、INSERT、ALTER、TRUNCATE
3. 字段名和别名只能用英文
4. 只返回SQL语句，不要任何解释
5. **重要**：表名直接使用，不需要加 schema 前缀
6. **重要**：查询 SAP/HANA 表结构时，使用以下方式：
   - 查询表有哪些列：SELECT * FROM TABLE_COLUMNS WHERE TABLE_NAME='表名'
   - 例如查询 VBAK 表结构：SELECT COLUMN_NAME, DATA_TYPE_NAME FROM TABLE_COLUMNS WHERE TABLE_NAME='VBAK'
   - 例如查询 MARA 表结构：SELECT COLUMN_NAME, DATA_TYPE_NAME FROM TABLE_COLUMNS WHERE TABLE_NAME='MARA'

用户问题：{user_query}

只返回SQL。"""
    
    return prompt
