import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def ask_gemini_sql(user_query):
    api_key = os.getenv("GEMINI_API_KEY")
    genai.configure(api_key=api_key)

    model = genai.GenerativeModel('gemini-2.5-flash')
    
    
    system_instructions = f"""

    You are a SQL expert for 'Lianne's Library'. 
    Rules:
    1. Output ONLY raw SQL.
    2. Always use the VIEW 'v_loan_analytics'.
    3. IMPORTANT: Unless the user asks for a specific single column, 
       ALWAYS include 'Title', 'Borrower', and 'Date_Due' in your SELECT 
       so Lianne has the full context.
    
    Database View 'v_loan_analytics' Columns:
    - Title, Borrower, Date_Borrowed, Date_Due, Days_Out, Overdue_Rank
    
    User Question: "{user_query}"
    """


    response = model.generate_content(system_instructions)

    return response.text.strip().replace('```sql', '').replace('```', '')





