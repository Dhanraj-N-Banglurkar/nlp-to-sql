import sqlite3
import re
from typing import List, Tuple, Any

class QueryExecutor:
    """
    Executes SQL queries with security validation.
    Only allows safe, read-only SELECT queries.
    """
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.allowed_keywords = ['SELECT', 'FROM', 'WHERE', 'ORDER', 'BY', 'LIMIT', 'GROUP', 'HAVING', 'AS', 'COUNT', 'AVG', 'SUM', 'MAX', 'MIN']
    
    def validate_query(self, sql_query: str) -> bool:
        """
        Validate that the query is safe to execute.
        Only allows SELECT queries.
        """
        sql_upper = sql_query.upper().strip()
        
        # Must start with SELECT
        if not sql_upper.startswith('SELECT'):
            raise ValueError("Only SELECT queries are allowed")
        
        # Check for dangerous keywords
        dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE', 'TRUNCATE', 'EXEC', 'EXECUTE']
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                raise ValueError(f"Dangerous keyword '{keyword}' is not allowed")
        
        # Check for semicolons (prevent multiple queries)
        if ';' in sql_query.rstrip(';'):
            raise ValueError("Multiple queries are not allowed")
        
        # Check for comments (prevent SQL injection)
        if '--' in sql_query or '/*' in sql_query:
            raise ValueError("Comments are not allowed in queries")
        
        return True
    
    def execute_query(self, sql_query: str) -> Tuple[List[Tuple[Any, ...]], List[str]]:
        """
        Execute a validated SQL query and return results.
        Returns: (results, column_names)
        """
        # Validate query
        self.validate_query(sql_query)
        
        # Connect to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Execute query
            cursor.execute(sql_query)
            results = cursor.fetchall()
            
            # Get column names
            column_names = [description[0] for description in cursor.description]
            
            return results, column_names
            
        except sqlite3.Error as e:
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
