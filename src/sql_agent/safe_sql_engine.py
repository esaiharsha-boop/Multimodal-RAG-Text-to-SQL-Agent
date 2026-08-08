"""
Schema-Aware Text-to-SQL Engine with AST Safety Validation & Schema Discovery.
Ensures zero SQL injection, blocks destructive queries (DROP/DELETE/UPDATE),
and prevents schema hallucinations.
"""

import sqlite3
import sqlglot
from sqlglot import exp
import pandas as pd
from typing import Dict, List, Any, Tuple

FORBIDDEN_KEYWORDS = {"DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "CREATE", "EXEC", "EXECUTE"}

class SafeSQLEngine:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.schema_info: Dict[str, List[str]] = {}
        self.discover_schema()

    def discover_schema(self) -> Dict[str, List[str]]:
        """
        Inspect relational database tables and column schemas.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall() if not row[0].startswith("sqlite_")]
        
        self.schema_info = {}
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table});")
            cols = [col[1] for col in cursor.fetchall()]
            self.schema_info[table] = cols

        conn.close()
        return self.schema_info

    def get_schema_prompt_summary(self) -> str:
        """Format database schema into concise LLM system context prompt."""
        summary = ["Database Schema Summary:"]
        for table, cols in self.schema_info.items():
            summary.append(f"- Table '{table}': Columns ({', '.join(cols)})")
        return "\n".join(summary)

    def validate_sql(self, sql_query: str) -> Tuple[bool, str]:
        """
        Validate SQL query using AST parsing (sqlglot).
        Rejects destructive queries, non-SELECT statements, and injection attacks.
        """
        sql_clean = sql_query.strip().strip(";").strip()
        
        # 1. Keyword check
        tokens = [t.upper() for t in sql_clean.split()]
        for word in FORBIDDEN_KEYWORDS:
            if word in tokens:
                return False, f"Security Violation: Query contains forbidden statement '{word}'"

        # 2. AST parsing via sqlglot
        try:
            parsed = sqlglot.parse_one(sql_clean)
            if not isinstance(parsed, (exp.Select, exp.Union)):
                return False, f"Security Violation: Query must be a SELECT statement, got {type(parsed)}"
        except Exception as e:
            return False, f"SQL Syntax Error: {e}"

        # 3. Check table existence
        for table in parsed.find_all(exp.Table):
            tbl_name = table.name.lower()
            if tbl_name and tbl_name not in [t.lower() for t in self.schema_info.keys()]:
                return False, f"Schema Hallucination: Table '{tbl_name}' does not exist in database"

        return True, "SQL Query Validated"

    def execute_query(self, sql_query: str) -> Dict[str, Any]:
        """
        Validate and execute SQL query safely.
        """
        is_valid, msg = self.validate_sql(sql_query)
        if not is_valid:
            return {
                "success": False,
                "error": msg,
                "query": sql_query,
                "columns": [],
                "rows": [],
                "markdown_table": ""
            }

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(sql_query, conn)
            conn.close()

            # Convert to markdown table format
            markdown_table = df.head(10).to_markdown(index=False) if len(df) > 0 else "No rows returned."

            return {
                "success": True,
                "error": None,
                "query": sql_query,
                "columns": list(df.columns),
                "rows": df.to_dict(orient="records"),
                "total_rows": len(df),
                "markdown_table": markdown_table
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Execution Error: {str(e)}",
                "query": sql_query,
                "columns": [],
                "rows": [],
                "markdown_table": ""
            }

    def text_to_sql_rules_router(self, user_question: str) -> str:
        """
        Deterministic rule-based SQL generator for common analytics questions.
        """
        q_lower = user_question.lower()

        if "total revenue" in q_lower or "overall revenue" in q_lower or "gross revenue" in q_lower:
            return "SELECT SUM(revenue) AS total_revenue FROM sales_transactions;"
        elif "revenue by region" in q_lower or "regional revenue" in q_lower:
            return "SELECT region, SUM(revenue) AS regional_revenue FROM sales_transactions GROUP BY region ORDER BY regional_revenue DESC;"
        elif "top customer" in q_lower or "highest contract" in q_lower:
            return "SELECT customer_name, account_tier, contract_annual_value FROM customer_accounts ORDER BY contract_annual_value DESC LIMIT 5;"
        elif "churn risk" in q_lower or "high risk customer" in q_lower:
            return "SELECT customer_name, churn_risk_score, region FROM customer_accounts WHERE churn_risk_score > 0.35 ORDER BY churn_risk_score DESC;"
        elif "transactions by category" in q_lower or "product category" in q_lower:
            return "SELECT product_category, COUNT(*) AS tx_count, SUM(revenue) AS category_revenue FROM sales_transactions GROUP BY product_category ORDER BY category_revenue DESC;"
        else:
            return "SELECT region, COUNT(*) AS total_tx, SUM(revenue) AS total_revenue FROM sales_transactions GROUP BY region;"

if __name__ == "__main__":
    db_file = "sample_data/enterprise_sales.db"
    if os.path.exists(db_file):
        engine = SafeSQLEngine(db_file)
        print(engine.get_schema_prompt_summary())
        
        # Test validation
        valid_res = engine.execute_query("SELECT region, SUM(revenue) FROM sales_transactions GROUP BY region;")
        print("Valid Query Result:")
        print(valid_res["markdown_table"])

        # Test malicious injection query
        invalid_res = engine.execute_query("DROP TABLE sales_transactions; SELECT * FROM sales_transactions;")
        print("Malicious Query Rejection:")
        print(invalid_res)
