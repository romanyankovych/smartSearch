"""
Date Parser Module
Converts natural language date expressions to datetime ranges
"""

import re
from datetime import datetime, timedelta
from typing import Tuple, Optional


class DateParser:
    """Parse natural language date expressions into datetime ranges"""
    
    @staticmethod
    def parse_date_expression(expression: str) -> Tuple[datetime, datetime]:
        """
        Convert natural language date expression to datetime range
        
        Args:
            expression: Date expression like "last week", "yesterday", etc.
            
        Returns:
            Tuple of (start_datetime, end_datetime)
        """
        if not expression or expression.lower() == 'null':
            # Default to last 30 days if no date specified
            now = datetime.now()
            return (now - timedelta(days=30), now)
        
        expression = expression.lower().strip()
        now = datetime.now()
        
        # Yesterday
        if 'yesterday' in expression:
            start = now - timedelta(days=1)
            return (
                start.replace(hour=0, minute=0, second=0, microsecond=0),
                start.replace(hour=23, minute=59, second=59, microsecond=999999)
            )
        
        # Last night / tonight
        if 'last night' in expression or 'tonight' in expression:
            if 'last night' in expression:
                start = now - timedelta(days=1)
            else:
                start = now
            return (
                start.replace(hour=18, minute=0, second=0, microsecond=0),
                start.replace(hour=23, minute=59, second=59, microsecond=999999)
            )
        
        # Last week
        if 'last week' in expression:
            start = now - timedelta(weeks=1)
            return (
                start.replace(hour=0, minute=0, second=0, microsecond=0),
                now
            )
        
        # Last month
        if 'last month' in expression:
            start = now - timedelta(days=30)
            return (
                start.replace(hour=0, minute=0, second=0, microsecond=0),
                now
            )
        
        # Last year
        if 'last year' in expression:
            start = now - timedelta(days=365)
            return (
                start.replace(hour=0, minute=0, second=0, microsecond=0),
                now
            )
        
        # Last N days
        days_match = re.search(r'last (\d+) days?', expression)
        if days_match:
            days = int(days_match.group(1))
            start = now - timedelta(days=days)
            return (
                start.replace(hour=0, minute=0, second=0, microsecond=0),
                now
            )
        
        # Last weekend
        if 'last weekend' in expression:
            days_since_monday = now.weekday()
            last_sunday = now - timedelta(days=days_since_monday + 1)
            last_saturday = last_sunday - timedelta(days=1)
            return (
                last_saturday.replace(hour=0, minute=0, second=0, microsecond=0),
                last_sunday.replace(hour=23, minute=59, second=59, microsecond=999999)
            )
        
        # Last Friday, Last Monday, etc.
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for i, day in enumerate(weekdays):
            if f'last {day}' in expression:
                days_back = (now.weekday() - i) % 7
                if days_back == 0:
                    days_back = 7
                target_day = now - timedelta(days=days_back)
                return (
                    target_day.replace(hour=0, minute=0, second=0, microsecond=0),
                    target_day.replace(hour=23, minute=59, second=59, microsecond=999999)
                )
        
        # Last summer (June-August of previous year)
        if 'last summer' in expression:
            last_year = now.year - 1
            return (
                datetime(last_year, 6, 1, 0, 0, 0),
                datetime(last_year, 8, 31, 23, 59, 59)
            )
        
        # Specific year (e.g., "2023", "1990")
        year_match = re.search(r'\b(19\d{2}|20\d{2})\b', expression)
        if year_match:
            year = int(year_match.group(1))
            return (
                datetime(year, 1, 1, 0, 0, 0),
                datetime(year, 12, 31, 23, 59, 59)
            )
        
        # Specific month and year (e.g., "July 2023", "September")
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        for month_name, month_num in months.items():
            if month_name in expression:
                # Check for year
                year_match = re.search(r'\b(20\d{2})\b', expression)
                if year_match:
                    year = int(year_match.group(1))
                else:
                    year = now.year
                
                # Calculate last day of month
                if month_num == 12:
                    last_day = 31
                else:
                    next_month = datetime(year, month_num + 1, 1)
                    last_day = (next_month - timedelta(days=1)).day
                
                return (
                    datetime(year, month_num, 1, 0, 0, 0),
                    datetime(year, month_num, last_day, 23, 59, 59)
                )
        
        # From X to/till Y patterns
        from_to_pattern = r'from\s+(\d{1,2})(?:st|nd|rd|th)?\s+(?:to|till|of)?\s+(\d{1,2})(?:st|nd|rd|th)?'
        from_to_match = re.search(from_to_pattern, expression)
        if from_to_match:
            start_day = int(from_to_match.group(1))
            end_day = int(from_to_match.group(2))
            
            # Find month
            month_num = now.month
            year = now.year
            for month_name, m_num in months.items():
                if month_name in expression:
                    month_num = m_num
                    break
            
            return (
                datetime(year, month_num, start_day, 0, 0, 0),
                datetime(year, month_num, end_day, 23, 59, 59)
            )
        
        # Specific day pattern (e.g., "21st of September", "3rd to 10th July")
        day_pattern = r'(\d{1,2})(?:st|nd|rd|th)?'
        day_match = re.search(day_pattern, expression)
        if day_match:
            day = int(day_match.group(1))
            
            # Find month
            month_num = now.month
            year = now.year
            for month_name, m_num in months.items():
                if month_name in expression:
                    month_num = m_num
                    break
            
            return (
                datetime(year, month_num, day, 0, 0, 0),
                datetime(year, month_num, day, 23, 59, 59)
            )
        
        # Default: last 24 hours
        return (now - timedelta(days=1), now)
    
    @staticmethod
    def format_datetime(dt: datetime) -> str:
        """Format datetime for SQL query"""
        return dt.strftime('%Y-%m-%d %H:%M:%S')


