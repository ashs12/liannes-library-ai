from src.chatbot import ask_gemini_sql

print("Testing the Library Brain...")
query = ask_gemini_sql("Who has had a book for the longest?")
print(f"The AI generated this SQL: {query}")