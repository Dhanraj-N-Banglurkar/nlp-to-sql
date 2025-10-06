import streamlit as st
import sqlite3
import json
import os
from datetime import datetime
from nlp_processor import NLPProcessor
from query_executor import QueryExecutor

# Page configuration
st.set_page_config(
    page_title="Natural Language to SQL Converter",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Main header - visible on all backgrounds */
    .main-header {
        font-size: 2.8rem;
        font-weight: bold;
        color: #3b82f6;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .sub-header {
        font-size: 1.3rem;
        color: #64748b;
        margin-bottom: 2rem;
        font-weight: 500;
    }
    
    /* SQL code box with better styling */
    .sql-box {
        background-color: #1e293b;
        color: #10b981;
        padding: 1.5rem;
        border-radius: 0.75rem;
        font-family: 'Courier New', monospace;
        margin: 1rem 0;
        border: 2px solid #334155;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Query history with better contrast */
    .query-history-item {
        background-color: #f8fafc;
        padding: 1rem;
        border-radius: 0.75rem;
        margin-bottom: 0.75rem;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        color: #1e293b;
    }
    
    .query-history-item strong {
        color: #1e293b;
        font-size: 0.9rem;
    }
    
    .query-history-item em {
        color: #475569;
        font-size: 0.95rem;
    }
    
    .query-history-item small {
        color: #64748b;
    }
    
    /* Success and error messages */
    .success-message {
        color: #10b981;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .error-message {
        color: #ef4444;
        font-weight: bold;
        font-size: 1.1rem;
    }
    
    /* Improve button styling */
    .stButton button {
        border-radius: 0.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Better text area styling */
    .stTextArea textarea {
        border-radius: 0.5rem;
        border: 2px solid #e2e8f0;
        font-size: 1rem;
    }
    
    /* Metrics styling */
    .stMetric {
        background-color: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'nlp_processor' not in st.session_state:
    st.session_state.nlp_processor = NLPProcessor()
if 'query_executor' not in st.session_state:
    st.session_state.query_executor = QueryExecutor('cities.db')

st.markdown('<div class="main-header">🔍 Natural Language to SQL Converter</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Query your database using everyday English - No SQL knowledge required!</div>', unsafe_allow_html=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Query input section
    st.subheader("💬 Enter Your Query")
    
    # Example queries
    with st.expander("📝 Example Queries - Click to expand"):
        st.markdown("""
        **Basic Queries:**
        - Show all cities in India
        - List cities in China
        - Display all cities
        
        **Filtering & Sorting:**
        - Top 5 cities by population
        - Cities with population over 20000000
        - Largest city by area
        - Cities sorted by density
        
        **Aggregations:**
        - What is the average population?
        - Count cities by continent
        - Total population of all cities
        - Maximum area among cities
        
        **Advanced:**
        - Cities in Asia sorted by density
        - Show cities founded after 1500
        - Cities with area greater than 1000 square km
        """)
    
    # Natural language input
    user_query = st.text_area(
        "Type your question here:",
        height=100,
        placeholder="e.g., Show all cities in India with population over 10 million"
    )
    
    # Query button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 4])
    with col_btn1:
        execute_button = st.button("🚀 Execute Query", type="primary", use_container_width=True)
    with col_btn2:
        clear_button = st.button("🗑️ Clear", use_container_width=True)
    
    if clear_button:
        st.rerun()
    
    # Process query
    if execute_button and user_query:
        with st.spinner("🔄 Processing your query..."):
            try:
                # Convert natural language to SQL
                sql_query = st.session_state.nlp_processor.convert_to_sql(user_query)
                
                st.markdown("### 📝 Generated SQL Query")
                st.code(sql_query, language="sql")
                
                # Execute query
                results, columns = st.session_state.query_executor.execute_query(sql_query)
                
                st.markdown("### 📊 Query Results")
                if results:
                    st.success(f"✅ Successfully retrieved {len(results)} result(s)")
                    
                    # Convert to dataframe for better display
                    import pandas as pd
                    df = pd.DataFrame(results, columns=columns)
                    st.dataframe(df, use_container_width=True, height=400)
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Results as CSV",
                        data=csv,
                        file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                    
                    # Add to history
                    history_item = {
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'natural_query': user_query,
                        'sql_query': sql_query,
                        'result_count': len(results)
                    }
                    st.session_state.query_history.insert(0, history_item)
                    
                    # Keep only last 10 queries
                    if len(st.session_state.query_history) > 10:
                        st.session_state.query_history = st.session_state.query_history[:10]
                else:
                    st.info("ℹ️ Query executed successfully but returned no results. Try modifying your query.")
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Tip: Try rephrasing your query or check the example queries above.")
    
    elif execute_button and not user_query:
        st.warning("⚠️ Please enter a query first.")

# Sidebar - Query History
with col2:
    st.subheader("📜 Query History")
    
    if st.session_state.query_history:
        for idx, item in enumerate(st.session_state.query_history):
            with st.container():
                st.markdown(f"""
                <div class="query-history-item">
                    <strong>🕐 {item['timestamp']}</strong><br>
                    <em>{item['natural_query'][:60]}{'...' if len(item['natural_query']) > 60 else ''}</em><br>
                    <small>📊 Results: {item['result_count']}</small>
                </div>
                """, unsafe_allow_html=True)
                
                col_rerun, col_copy = st.columns(2)
                with col_rerun:
                    if st.button(f"🔄 Re-run", key=f"rerun_{idx}", use_container_width=True):
                        st.session_state.rerun_query = item['natural_query']
                        st.rerun()
                with col_copy:
                    if st.button(f"📋 Copy SQL", key=f"copy_{idx}", use_container_width=True):
                        st.code(item['sql_query'], language="sql")
                
                st.markdown("---")
        
        if st.button("🗑️ Clear All History", use_container_width=True, type="secondary"):
            st.session_state.query_history = []
            st.rerun()
    else:
        st.info("📝 No query history yet. Execute a query to see it here!")

# Database info section
with st.sidebar:
    st.header("📊 Database Information")
    
    st.subheader("Cities Table Schema")
    st.code("""
id: INTEGER (Primary Key)
name: TEXT
country: TEXT
population: INTEGER
area: REAL
density: REAL
continent: TEXT
founded_year: INTEGER
    """, language="text")
    
    # Show database stats
    try:
        conn = sqlite3.connect('cities.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cities")
        total_cities = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT country) FROM cities")
        total_countries = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT continent) FROM cities")
        total_continents = cursor.fetchone()[0]
        
        conn.close()
        
        st.markdown(f"""
        **Database Statistics:**
        - Total Cities: {total_cities}
        - Countries: {total_countries}
        - Continents: {total_continents}
        """)
        
    except Exception as e:
        st.error(f"Could not load database stats: {str(e)}")
    
    st.markdown("---")
    st.subheader("🔒 Security Features")
    st.markdown("""
    - ✅ Read-only queries (SELECT only)
    - ✅ SQL injection prevention
    - ✅ Query validation
    - ✅ Safe execution environment
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <small>Natural Language to SQL Converter | Built with Streamlit, NLTK & SQLite</small>
</div>
""", unsafe_allow_html=True)
