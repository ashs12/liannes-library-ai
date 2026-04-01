from database.db_manager import get_db_engine
from sqlalchemy import text

def test_db():
    print("Starting Connection Test")

    try:
        engine = get_db_engine()

        with engine.connect() as connection:
            result = connection.execute(text("SELECT 'Connection Successful'"))

            message = result.fetchone()[0]
            print(f"Server says: {message}")

            table_query = connection.execute(text("SHOW TABLES"))
            tables = [row[0] for row in table_query]

            if tables:
                print(f"Found {len(tables)} tables : {', '.join(tables)}")

            else:
                print("Connected but no tables found.please check if you ran schema.sql in workbench")

    except Exception as e:
        print("Connection Failed")
        print(f"Details: {e}")


def seed_data(engine):
    
    print("library for Lianne...")
    try:
        with engine.connect() as conn:
            
            genres = ['Sci-Fi', 'Fantasy', 'Mystery', 'Biography', 'History', 'Self-Help', 'Thriller']
            for g in genres:
                conn.execute(text("INSERT IGNORE INTO Genres (Genre_Name) VALUES (:name)"), {"name": g})
            
            authors = [
                ('Frank', 'Herbert', 'Sci-Fi Legend'),
                ('J.K.', 'Rowling', 'Fantasy Icon'),
                ('Walter', 'Isaacson', 'Biographer'),
                ('Stephen', 'King', 'Horror/Thriller King'),
                ('Agatha', 'Christie', 'Mystery Queen')
            ]
            for f, l, b in authors:
                conn.execute(text("INSERT IGNORE INTO Authors (First_Name, Last_Name, Bio) VALUES (:f, :l, :b)"), {"f": f, "l": l, "b": b})

            books = [
                ('Dune', 1, 1, '9780441172719'),
                ('Harry Potter', 2, 2, '9780439708180'),
                ('Steve Jobs', 3, 3, '9781451648539'),
                ('The Shining', 4, 7, '9780307743657'),
                ('Murder on the Orient Express', 5, 3, '9780062073495')
            ]
            for title, auth_id, gen_id, isbn in books:
                conn.execute(text(
                    "INSERT IGNORE INTO Books (Title, Author_ID, Genre_ID, ISBN) VALUES (:t, :a, :g, :i)"),
                    {"t": title, "a": auth_id, "g": gen_id, "i": isbn}
                )

            locations = [
                ('10001', 'New York', 'NY'),
                ('90210', 'Beverly Hills', 'CA'),
                ('30301', 'Atlanta', 'GA')
            ]
            for z, c, s in locations:
                conn.execute(text("INSERT IGNORE INTO Locations (Zip_Code, City, State) VALUES (:z, :c, :s)"), 
                             {"z": z, "c": c, "s": s})

            friends = [
                ('Alice', 'Smith', 'alice@email.com', '10001'),
                ('Bob', 'Jones', 'bob@email.com', '90210'),
                ('Charlie', 'Brown', 'charlie@email.com', '30301')
            ]
            for f, l, e, z in friends:
                conn.execute(text(
                    "INSERT IGNORE INTO Borrowers (First_Name, Last_Name, Email, Zip_Code) VALUES (:f, :l, :e, :z)"),
                    {"f": f, "l": l, "e": e, "z": z}
                )

            loans = [
                (1, 1, '2026-03-01', '2026-03-15'), 
                (2, 2, '2026-03-10', '2026-03-24'),         
                (4, 3, '2026-01-01', '2026-01-15')          
            ]
            for b_id, bor_id, b_date, d_date in loans:
                conn.execute(text("""
                    INSERT IGNORE INTO Loans (Book_ID, Borrower_ID, Date_Borrowed, Date_Due) 
                    VALUES (:b, :bor, :bd, :dd)"""),
                    {"b": b_id, "bor": bor_id, "bd": b_date, "dd": d_date}
                )

            conn.commit()
            print(" Rich data seeded successfully!")
    except Exception as e:
        print(f" Seeding Error: {e}")


if __name__ == "__main__":

    engine = get_db_engine()

    test_db()

    seed_data(engine)








