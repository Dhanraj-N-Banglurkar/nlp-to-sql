import nltk
import re
from typing import Dict, List, Tuple
import zipfile

class NLPProcessor:
    """
    Processes natural language queries and converts them to SQL.
    Uses NLTK for tokenization and pattern matching.
    """
    
    def __init__(self):
        # Download required NLTK data with error handling for corrupted files
        self._download_nltk_data()
        
        from nltk.corpus import stopwords
        self.stop_words = set(stopwords.words('english'))
        
        # Define SQL keywords and patterns
        self.aggregation_keywords = {
            'average': 'AVG',
            'avg': 'AVG',
            'mean': 'AVG',
            'sum': 'SUM',
            'total': 'SUM',
            'count': 'COUNT',
            'number': 'COUNT',
            'how many': 'COUNT',
            'maximum': 'MAX',
            'max': 'MAX',
            'largest': 'MAX',
            'biggest': 'MAX',
            'highest': 'MAX',
            'minimum': 'MIN',
            'min': 'MIN',
            'smallest': 'MIN',
            'lowest': 'MIN'
        }
        
        self.comparison_operators = {
            'greater than': '>',
            'more than': '>',
            'over': '>',
            'above': '>',
            'less than': '<',
            'below': '<',
            'under': '<',
            'equal to': '=',
            'equals': '=',
            'is': '='
        }
        
        self.sort_keywords = {
            'sorted': 'ORDER BY',
            'sort': 'ORDER BY',
            'order': 'ORDER BY',
            'ascending': 'ASC',
            'descending': 'DESC',
            'desc': 'DESC',
            'asc': 'ASC'
        }
        
        # Database columns
        self.columns = ['id', 'name', 'country', 'population', 'area', 'density', 'continent', 'founded_year']
    
    def _download_nltk_data(self):
        """Download required NLTK data with error handling for corrupted files."""
        required_packages = [
            ('tokenizers/punkt_tab', 'punkt_tab'),
            ('tokenizers/punkt', 'punkt'),
            ('corpora/stopwords', 'stopwords'),
            ('taggers/averaged_perceptron_tagger', 'averaged_perceptron_tagger')
        ]
        
        for resource_path, package_name in required_packages:
            try:
                # Try to find the resource
                nltk.data.find(resource_path)
            except (LookupError, zipfile.BadZipFile, Exception) as e:
                # If not found or corrupted, download it
                print(f"Downloading NLTK {package_name}...")
                try:
                    nltk.download(package_name, quiet=False)
                except Exception as download_error:
                    print(f"Warning: Could not download {package_name}: {download_error}")
                    # Continue anyway, might work with other packages
    
    def convert_to_sql(self, natural_query: str) -> str:
        """
        Convert natural language query to SQL.
        """
        query_lower = natural_query.lower().strip()
        
        # Tokenize
        tokens = nltk.word_tokenize(query_lower)
        
        # Initialize SQL components
        select_clause = "*"
        where_conditions = []
        order_by = ""
        limit = ""
        group_by = ""
        
        # Check for aggregation
        agg_function = None
        agg_column = None
        for keyword, sql_func in self.aggregation_keywords.items():
            if keyword in query_lower:
                agg_function = sql_func
                # Determine which column to aggregate
                if 'population' in query_lower:
                    agg_column = 'population'
                elif 'area' in query_lower:
                    agg_column = 'area'
                elif 'density' in query_lower:
                    agg_column = 'density'
                elif 'founded' in query_lower or 'year' in query_lower:
                    agg_column = 'founded_year'
                break
        
        # Build SELECT clause
        if agg_function:
            if agg_function == 'COUNT':
                select_clause = "COUNT(*) as count"
            elif agg_column:
                select_clause = f"{agg_function}({agg_column}) as result"
            else:
                select_clause = f"{agg_function}(*) as result"
        
        # Check for GROUP BY
        if 'by continent' in query_lower or 'per continent' in query_lower:
            group_by = "GROUP BY continent"
            select_clause = "continent, COUNT(*) as count"
        elif 'by country' in query_lower or 'per country' in query_lower:
            group_by = "GROUP BY country"
            select_clause = "country, COUNT(*) as count"
        
        # Extract WHERE conditions
        
        # Country filter
        country_match = re.search(r'in\s+(\w+)', query_lower)
        if country_match:
            country = country_match.group(1).capitalize()
            where_conditions.append(f"country = '{country}'")
        
        # Continent filter
        continents = ['asia', 'europe', 'africa', 'north america', 'south america', 'oceania', 'antarctica']
        for continent in continents:
            if continent in query_lower:
                where_conditions.append(f"continent = '{continent.title()}'")
                break
        
        # Numeric comparisons
        for phrase, operator in self.comparison_operators.items():
            if phrase in query_lower:
                # Extract number
                number_match = re.search(rf'{phrase}\s+(\d+)', query_lower)
                if number_match:
                    number = number_match.group(1)
                    # Determine column
                    if 'population' in query_lower:
                        where_conditions.append(f"population {operator} {number}")
                    elif 'area' in query_lower:
                        where_conditions.append(f"area {operator} {number}")
                    elif 'density' in query_lower:
                        where_conditions.append(f"density {operator} {number}")
                    elif 'founded' in query_lower or 'year' in query_lower:
                        where_conditions.append(f"founded_year {operator} {number}")
        
        # Check for TOP N queries
        top_match = re.search(r'top\s+(\d+)', query_lower)
        if top_match:
            limit = f"LIMIT {top_match.group(1)}"
            # Determine sort column
            if 'population' in query_lower:
                order_by = "ORDER BY population DESC"
            elif 'area' in query_lower:
                order_by = "ORDER BY area DESC"
            elif 'density' in query_lower:
                order_by = "ORDER BY density DESC"
        
        # Check for sorting
        if 'sorted' in query_lower or 'sort' in query_lower or 'order' in query_lower:
            sort_direction = 'DESC' if 'descending' in query_lower or 'desc' in query_lower else 'ASC'
            if 'population' in query_lower:
                order_by = f"ORDER BY population {sort_direction}"
            elif 'area' in query_lower:
                order_by = f"ORDER BY area {sort_direction}"
            elif 'density' in query_lower:
                order_by = f"ORDER BY density {sort_direction}"
            elif 'name' in query_lower:
                order_by = f"ORDER BY name {sort_direction}"
        
        # Check for "largest" or "smallest" without TOP
        if ('largest' in query_lower or 'biggest' in query_lower) and not top_match:
            if 'population' in query_lower:
                order_by = "ORDER BY population DESC"
                limit = "LIMIT 1"
            elif 'area' in query_lower:
                order_by = "ORDER BY area DESC"
                limit = "LIMIT 1"
        
        if ('smallest' in query_lower or 'lowest' in query_lower) and not top_match:
            if 'population' in query_lower:
                order_by = "ORDER BY population ASC"
                limit = "LIMIT 1"
            elif 'area' in query_lower:
                order_by = "ORDER BY area ASC"
                limit = "LIMIT 1"
        
        # Build final SQL query
        sql_query = f"SELECT {select_clause} FROM cities"
        
        if where_conditions:
            sql_query += " WHERE " + " AND ".join(where_conditions)
        
        if group_by:
            sql_query += f" {group_by}"
        
        if order_by:
            sql_query += f" {order_by}"
        
        if limit:
            sql_query += f" {limit}"
        
        return sql_query
