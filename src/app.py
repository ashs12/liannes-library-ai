import streamlit as st
import pandas as pd
from database.db_manager import get_db_engine
from sqlalchemy import text
from src.chatbot import ask_gemini_sql

def get_library_data():
    engine = get_db_engine()

    with engine.connect() as conn:
        query = text(""" Select b.Title,
                     
                     concat(a.First_Name, ' ', a.Last_Name) as Author, g.Genre_Name as Genre

                     from Books b join Authors a on b.Author_ID = a.Author_ID
                     join Genres g on b.Genre_ID = g.Genre_ID """)
        
        return pd.read_sql(query, conn)
    

def add_new_book(title, author_first, author_last, genre_name, isbn):
    engine = get_db_engine()
    with engine.connect() as conn:
    
        conn.execute(text("INSERT IGNORE INTO Genres (Genre_Name) VALUES (:g)"), {"g": genre_name})
        genre_id = conn.execute(text("SELECT Genre_ID FROM Genres WHERE Genre_Name = :g"), {"g": genre_name}).scalar()
        
    
        conn.execute(text("INSERT IGNORE INTO Authors (First_Name, Last_Name) VALUES (:f, :l)"), 
                     {"f": author_first, "l": author_last})
        
        author_id = conn.execute(text("SELECT Author_ID FROM Authors WHERE First_Name = :f AND Last_Name = :l"), 
                                 {"f": author_first, "l": author_last}).scalar()
        
        conn.execute(text("INSERT INTO Books (Title, Author_ID, Genre_ID, ISBN) VALUES (:t, :a, :g, :i)"),
                     {"t": title, "a": author_id, "g": genre_id, "i": isbn})
        conn.commit()
    

def render_dashboard():
    st.subheader("Your Collection at a glance")

    df = get_library_data()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Books", len(df))
    col2.metric("Unique Genres", df['Genre'].nunique())
    col3.metric("Friends", "3")

    st.dataframe(df, use_container_width=True)
    st.divider()
    st.subheader("Librarian's Recommendation")
    
    if st.button("🔍 Run A Search"):
        query = text("""
            SELECT Title FROM Books 
            WHERE Genre_ID = (
                SELECT Genre_ID FROM Books 
                GROUP BY Genre_ID 
                ORDER BY COUNT(*) DESC LIMIT 1
            )
            LIMIT 5;
        """)
        engine = get_db_engine()

        with engine.connect() as conn:
            recommendations = pd.read_sql(query, conn)
            st.write("Since you love this genre, here are more books you own:")
            st.table(recommendations)



def render_sidebar_alerts():

    engine = get_db_engine()
    
    query = text("""
        SELECT Title, Borrower, Date_Due 
        FROM v_loan_analytics 
        WHERE Date_Due < CURDATE()
    """)

    try:
        with engine.connect() as conn:
            overdue_df = pd.read_sql(query, conn)
        

        if not overdue_df.empty:
            st.sidebar.error("⚠️ OVERDUE ALERTS")
            for index, row in overdue_df.iterrows():
                st.sidebar.caption(f"**{row['Title']}**")
                st.sidebar.write(f" {row['Borrower']}")
                st.sidebar.write(f"Due: {row['Date_Due']}")
                st.sidebar.divider()
        else:
            st.sidebar.success("All books are on time!")
    except Exception as e:
        st.sidebar.warning("Could not load alerts.")



def add_new_borrower(first_name, last_name, email):

    engine = get_db_engine()

    with engine.connect() as conn:

        conn.execute(text("""
            INSERT INTO Borrowers (First_Name, Last_Name, Email) 
            VALUES (:f, :l, :e)
        """), {"f": first_name, "l": last_name, "e": email})

        conn.commit()


def main():
    st.set_page_config(page_title= "Lianne's Library", page_icon = "📚")
    st.title("Lianne's Personal Library")


    menu = st.sidebar.radio("Navigation", ["Dashboard", "Add Book", "Manage Friends","Lend a Book", "Ask AI"])

    st.sidebar.divider()
    render_sidebar_alerts()


    if menu == "Dashboard":
        render_dashboard()


    elif menu == "Add Book":
        st.subheader("Add a new book")
        with st.form("add_book_form"):
            t = st.text_input("Book Title")
            af = st.text_input("Author First Name")
            al = st.text_input("Author Last Name")
            g = st.selectbox("Genre", ["Sci-Fi", "Fantasy", "Mystery", "Biography", "History", "Other"])
            isbn = st.text_input("ISBN")

            if st.form_submit_button("Add To Collection"):
                if t and af and al:
                    add_new_book(t, af, al, g, isbn)
                    st.success(f"'{t}' has been added")
                else:
                    st.error("Please fill out the Title and Author.")


    elif menu == "Lend a Book":
        st.subheader("Lend a Book")
        engine = get_db_engine()

        books_df = pd.read_sql("SELECT Book_ID, Title FROM Books", engine)
        friends_df = pd.read_sql("SELECT Borrower_ID, First_Name FROM Borrowers", engine)

        if books_df.empty or friends_df.empty:
            st.warning("You need books and friends in the database before you can lend anything!")
        else:
            with st.form("lend_form"):
                b_choice = st.selectbox("Select Book", books_df['Title'])
                f_choice = st.selectbox("Friend", friends_df['First_Name'])
                due_date_input = st.date_input("Due Date") 

                if st.form_submit_button("Confirm Loan"):
                    try:

                        b_id = books_df.loc[books_df['Title'] == b_choice, 'Book_ID'].values[0]
                        f_id = friends_df.loc[friends_df['First_Name'] == f_choice, 'Borrower_ID'].values[0]
                        
                        with engine.connect() as conn:

                            conn.execute(text("""
                                INSERT INTO Loans (Book_ID, Borrower_ID, Date_Due) 
                                VALUES (:b, :f, :d)"""),
                                {"b": int(b_id), "f": int(f_id), "d": due_date_input}
                            )
                            conn.commit()
                        st.success(f"Success! {b_choice} is now with {f_choice}.")
                    except Exception as e:
                        st.error(f"Error logging loan: {e}")


    elif menu == "Ask AI":
        st.subheader("Ask your Library")
        st.write("Lianne ask me about your collection or who has your books!!")

        user_input = st.text_input("Example: 'Who has a book for the longest?' or 'List all mystery books'")

        if user_input:
            with st.spinner("Consulting the library archives..."):

                try:
    
                    generated_sql = ask_gemini_sql(user_input)
                    
                    engine = get_db_engine()
                    with engine.connect() as conn:
                        result_df = pd.read_sql(text(generated_sql), conn)
                    
                    if not result_df.empty:

                        st.success(f"AI Logic: `{generated_sql}`")
                        st.table(result_df)
                    else:
                        st.warning("No records found for that question.")
                        
                except Exception as e:
                    st.error(f"The AI got a bit confused! Generated SQL: `{generated_sql}`. Error: {e}")


    
    elif menu == "Manage Friends":
        st.subheader("👥 Add a New Friend to the Library")
        
        with st.form("add_friend_form"):
            f_name = st.text_input("First Name")
            l_name = st.text_input("Last Name")
            email = st.text_input("Email Address")
            
            if st.form_submit_button("Add Friend"):
                if f_name and l_name:
                    try:
                        add_new_borrower(f_name, l_name, email)
                        st.success(f"{f_name} {l_name} is now a registered borrower!")
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:

                    st.warning("Please provide at least a name!")
                    st.divider()
                    
        st.write("Current Friends")
        engine = get_db_engine()
        friends_df = pd.read_sql("SELECT First_Name, Last_Name, Email FROM Borrowers", engine)
        st.table(friends_df)

    else:
        st.info(f"The '{menu}' section is under construction.")


if __name__ == "__main__":
    main()