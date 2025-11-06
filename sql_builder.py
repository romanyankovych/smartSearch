"""
SQL Query Builder Module
Builds and executes safe SQL queries from parsed data
"""

import sqlite3
from typing import Dict, Any, List, Tuple
from date_parser import DateParser


class SQLQueryBuilder:
    """Build and execute SQL queries from structured data"""
    
    def __init__(self, db_path: str = "intelligence.db"):
        """
        Initialize SQL builder
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.date_parser = DateParser()
    
    def build_and_execute(self, parsed_data: Dict[str, Any]) -> Tuple[str, List[Any], List[Dict]]:
        """
        Build SQL query from parsed data and execute it
        
        Args:
            parsed_data: Structured data from LLM parser
            
        Returns:
            Tuple of (sql_query, parameters, results)
        """
        sql, params = self._build_query(parsed_data)
        results = self._execute_query(sql, params)
        return sql, params, results
    
    def _build_query(self, parsed_data: Dict[str, Any]) -> Tuple[str, List[Any]]:
        """
        Build SQL query from parsed data
        
        Args:
            parsed_data: Parsed query structure
            
        Returns:
            Tuple of (sql_query_string, parameters_list)
        """
        table = parsed_data.get('primary_table', 'events')
        location = parsed_data.get('location', '')
        event_type = parsed_data.get('event_type', '')
        infra_type = parsed_data.get('infrastructure_type', '')
        date_expr = parsed_data.get('date_expression', '')
        search_terms = parsed_data.get('search_terms', [])
        
        # Build WHERE clauses
        where_clauses = []
        params = []
        
        # Location filter
        if location and location.lower() != 'null':
            if table == 'events':
                where_clauses.append("(location LIKE ? OR countryCode LIKE ? OR title LIKE ?)")
                params.extend([f'%{location}%', f'%{location}%', f'%{location}%'])
            elif table == 'location':
                where_clauses.append("(locName LIKE ? OR locAddrs LIKE ? OR countryCode LIKE ?)")
                params.extend([f'%{location}%', f'%{location}%', f'%{location}%'])
            elif table == 'vessels':
                where_clauses.append("(destination LIKE ? OR countryCode LIKE ?)")
                params.extend([f'%{location}%', f'%{location}%'])
            else:
                where_clauses.append("countryCode LIKE ?")
                params.append(f'%{location}%')
        
        # Event type filter
        if event_type and event_type.lower() != 'null' and table == 'events':
            where_clauses.append("(type LIKE ? OR subType LIKE ? OR title LIKE ?)")
            params.extend([f'%{event_type}%', f'%{event_type}%', f'%{event_type}%'])
        
        # Infrastructure type filter
        if infra_type and infra_type.lower() != 'null' and table == 'location':
            where_clauses.append("(locType LIKE ? OR locSubType LIKE ? OR locName LIKE ?)")
            params.extend([f'%{infra_type}%', f'%{infra_type}%', f'%{infra_type}%'])
        
        # Search terms
        if search_terms and table == 'events':
            for term in search_terms:
                if term and term.lower() not in ['null', 'none']:
                    where_clauses.append("(title LIKE ? OR description LIKE ?)")
                    params.extend([f'%{term}%', f'%{term}%'])
        
        # Date range filter
        if date_expr and date_expr.lower() != 'null':
            if self._table_has_timestamp(table):
                try:
                    start_date, end_date = self.date_parser.parse_date_expression(date_expr)
                    where_clauses.append("timestamp BETWEEN ? AND ?")
                    params.extend([
                        self.date_parser.format_datetime(start_date),
                        self.date_parser.format_datetime(end_date)
                    ])
                except Exception as e:
                    print(f"Warning: Could not parse date expression '{date_expr}': {e}")
        
        # Build final query based on table
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        
        if table == 'events':
            query = f"""
                SELECT edID, title, type, subType, location, timestamp, 
                       latitude, longitude, countryCode, dangerScore, fatalities, description
                FROM events
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        elif table == 'location':
            query = f"""
                SELECT locID, locName, locType, locSubType, locAddrs, 
                       countryCode, latitude, longitude, locOperator
                FROM location
                WHERE {where_sql}
                LIMIT 100
            """
        elif table == 'vessels':
            query = f"""
                SELECT vesselID, name, mmsi, callSign, destination,
                       latitude, longitude, timestamp, countryCode
                FROM vessels
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        elif table == 'radio':
            query = f"""
                SELECT edID, s2CellID, frequency, frequencyBand, countryCode,
                       latitude, longitude, timestamp
                FROM radio
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        elif table == 'mobility':
            query = f"""
                SELECT edID, s2CellID, countryCode, cityHASC, carrier,
                       latitude, longitude, timestamp
                FROM mobility
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        elif table == 'celltower':
            query = f"""
                SELECT edID, s2CellID, radio, operator, countryCode,
                       latitude, longitude, timestamp
                FROM celltower
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        elif table == 'wifi':
            query = f"""
                SELECT s2CellID, ssID, bssid, countryCode,
                       latitude, longitude
                FROM wifi
                WHERE {where_sql}
                LIMIT 100
            """
        else:
            # Fallback generic query
            query = f"""
                SELECT *
                FROM {table}
                WHERE {where_sql}
                LIMIT 100
            """
        
        return query, params
    
    def _table_has_timestamp(self, table: str) -> bool:
        """Check if table has timestamp column"""
        timestamp_tables = ['events', 'radio', 'vessels', 'mobility', 'celltower', 'location']
        return table in timestamp_tables
    
    def _execute_query(self, query: str, params: List[Any]) -> List[Dict]:
        """
        Execute SQL query and return results
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result dictionaries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            cursor = conn.cursor()
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            # Convert to list of dicts
            results = [dict(row) for row in rows]
            
            conn.close()
            return results
            
        except sqlite3.Error as e:
            raise Exception(f"Database error: {e}")
        except Exception as e:
            raise Exception(f"Query execution error: {e}")
    
    def get_table_columns(self, table: str) -> List[str]:
        """Get column names for a table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]
            conn.close()
            return columns
        except Exception:
            return []


