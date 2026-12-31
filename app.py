import os
import sqlite3
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Sample database create cheyyadam
conn = sqlite3.connect("students.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER, name TEXT, age INTEGER, marks INTEGER, city TEXT)")
cursor.execute("DELETE FROM students")
data = [
    (1, "Pragathi", 22, 95, "Hyderabad"),
    (2, "Ananya", 21, 88, "Bangalore"),
    (3, "Rahul", 23, 76, "Chennai"),
    (4, "Sneha", 22, 92, "Hyderabad"),
    (5, "Arjun", 21, 65, "Pune"),
    (6, "Kavya", 22, 99, "Bangalore"),
    (7, "Vikram", 23, 81, "Hyderabad"),
]
cursor.executemany("INSERT INTO students VALUES (?, ?, ?, ?, ?)", data)
conn.commit()

st.title("AI SQL Query Generator")
st.write("Ask a question in English, get SQL query and result")

with st.expander("View Sample Data"):
    df = pd.read_sql_query("SELECT * FROM students", conn)
    st.table(df)
schema = "Table: students, Columns: id, name, age, marks, city"
question = st.text_input("Enter your question", placeholder="Show top 5 students with highest marks")

if st.button("Generate SQL"):
    if question == "":
        st.warning("Please enter a question")
    else:
        prompt = f"""
        You are an expert SQL assistant.
        Database schema: {schema}
        Convert this question into a SQLite query.
        Give only the SQL query, no explanation, no markdown.
        Question: {question}
        """
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        sql_query = response.text.replace("```sql", "").replace("```", "").strip()

        st.subheader("Generated SQL Query")
        st.code(sql_query, language="sql")

        try:
            result = pd.read_sql_query(sql_query, conn)
            st.subheader("Result")
            st.table(result)
        except Exception as e:
            st.error(f"Error running query: {e}")