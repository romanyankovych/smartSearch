"""
Query Logger Module
Logs all queries and results for audit and debugging
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional


class QueryLogger:
    """Log queries, SQL, and results to file"""
    
    def __init__(self, log_file: str = "query_log.txt"):
        """
        Initialize logger
        
        Args:
            log_file: Path to log file
        """
        self.log_file = log_file
    
    def log_query(
        self,
        user_query: str,
        parsed_data: Optional[Dict[str, Any]] = None,
        sql_query: Optional[str] = None,
        sql_params: Optional[List[Any]] = None,
        result_count: Optional[int] = None,
        execution_time: Optional[float] = None,
        success: bool = True,
        error_message: Optional[str] = None
    ):
        """
        Log a query execution
        
        Args:
            user_query: Original natural language query
            parsed_data: Parsed structured data from LLM
            sql_query: Generated SQL query
            sql_params: SQL query parameters
            result_count: Number of results returned
            execution_time: Query execution time in seconds
            success: Whether query succeeded
            error_message: Error message if failed
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        log_entry = {
            "timestamp": timestamp,
            "user_query": user_query,
            "success": success
        }
        
        if parsed_data:
            log_entry["parsed_data"] = parsed_data
        
        if sql_query:
            log_entry["sql_query"] = sql_query.strip()
        
        if sql_params:
            log_entry["sql_params"] = sql_params
        
        if result_count is not None:
            log_entry["result_count"] = result_count
        
        if execution_time is not None:
            log_entry["execution_time_seconds"] = round(execution_time, 3)
        
        if error_message:
            log_entry["error"] = error_message
        
        # Write to log file
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"Warning: Failed to write to log file: {e}")
    
    def get_recent_logs(self, count: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent log entries
        
        Args:
            count: Number of recent entries to retrieve
            
        Returns:
            List of log entry dictionaries
        """
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Get last N lines
            recent_lines = lines[-count:] if len(lines) > count else lines
            
            # Parse JSON
            logs = []
            for line in recent_lines:
                try:
                    logs.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
            
            return logs
            
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"Warning: Failed to read log file: {e}")
            return []
    
    def clear_logs(self):
        """Clear all log entries"""
        try:
            with open(self.log_file, 'w') as f:
                f.write("")
            print(f"Log file '{self.log_file}' cleared")
        except Exception as e:
            print(f"Warning: Failed to clear log file: {e}")


