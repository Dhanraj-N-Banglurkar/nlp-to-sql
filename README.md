# Natural Language to SQL Converter (Streamlit Version)

A Python-based application that converts natural language queries into SQL statements using NLTK and executes them on a SQLite database.

## Features

- 🗣️ **Natural Language Processing**: Convert everyday English to SQL using NLTK
- 🔍 **Interactive UI**: Clean Streamlit interface for easy querying
- 📊 **Visual Results**: Display query results in formatted tables
- 📜 **Query History**: Track and re-run previous queries
- 🔒 **Security**: Read-only queries with SQL injection prevention
- 💾 **SQLite Database**: Sample cities database with 15 entries

## Technology Stack

- **Streamlit**: Interactive web interface
- **NLTK**: Natural language processing
- **SQLite**: Database management
- **Python**: Backend processing

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Create the Database**
   \`\`\`bash
   python scripts/create_database.py
   \`\`\`

2. **Install Dependencies**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

3. **Run the Application**
   \`\`\`bash
   streamlit run streamlit_app.py
   \`\`\`

4. **Open Your Browser**
   The app will automatically open at `http://localhost:8501`

## Usage

### Example Queries

Try these natural language queries:

- "Show all cities in India"
- "Top 5 cities by population"
- "What is the average population?"
- "Cities with population over 20000000"
- "Largest city by area"
- "Cities in Asia sorted by density"
- "Count cities by continent"
- "Show cities founded after 1500"

### Query Features

The NLP processor understands:

- **Filters**: country, continent, numeric comparisons
- **Aggregations**: COUNT, AVG, SUM, MAX, MIN
- **Sorting**: ascending/descending order
- **Limits**: TOP N queries
- **Grouping**: by country, continent

## Database Schema

\`\`\`sql
cities (
    id INTEGER PRIMARY KEY,
    name TEXT,
    country TEXT,
    population INTEGER,
    area REAL,
    density REAL,
    continent TEXT,
    founded_year INTEGER
)
\`\`\`

## Security Features

- ✅ Only SELECT queries allowed
- ✅ SQL injection prevention
- ✅ Query validation before execution
- ✅ No dangerous keywords (DROP, DELETE, etc.)
- ✅ Single query execution only

## Project Structure

\`\`\`
.
├── streamlit_app.py          # Main Streamlit application
├── nlp_processor.py           # NLTK-based NLP to SQL converter
├── query_executor.py          # Secure query execution
├── requirements.txt           # Python dependencies
├── scripts/
│   └── create_database.py    # Database setup script
└── cities.db                 # SQLite database (created after setup)
\`\`\`

## How It Works

1. **User Input**: Enter a natural language query in the text area
2. **NLP Processing**: NLTK tokenizes and analyzes the query
3. **SQL Generation**: Pattern matching converts query to SQL
4. **Validation**: Security checks ensure safe execution
5. **Execution**: Query runs on SQLite database
6. **Display**: Results shown in formatted table
7. **History**: Query saved for future reference

## Troubleshooting

### NLTK Data Not Found

If you see NLTK data errors, run:
\`\`\`python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
\`\`\`

### Database Not Found

Make sure you've run the database creation script:
\`\`\`bash
python scripts/create_database.py
\`\`\`

### Port Already in Use

If port 8501 is busy, specify a different port:
\`\`\`bash
streamlit run streamlit_app.py --server.port 8502
\`\`\`

## Future Enhancements

- 🤖 Integrate LlamaIndex for advanced NLP
- 🔗 Support for JOIN operations
- 📈 Add data visualization charts
- 💾 Export results to CSV/Excel
- 🌐 Multi-language support
- 🎯 Query suggestions based on schema

## License

MIT License - Feel free to use and modify for your projects.

## Support

For issues or questions, please check the troubleshooting section or review the code comments for detailed explanations.
