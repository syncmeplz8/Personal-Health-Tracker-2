import sqlite3

def create_connection():
    """ create a database connection to a SQLite database """
    conn = None
    try:
        conn = sqlite3.connect('health_tracker.db')
        print(f'successful connection with sqlite version {sqlite3.version}')
    except sqlite3.Error as e:
        print(e)
    return conn

def create_table(conn):
    """ create a table from the create_table_sql statement """
    try:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS health_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                weight REAL,
                sleep REAL,
                mood TEXT,
                stress INTEGER,
                exercise REAL
            );
        """)
    except sqlite3.Error as e:
        print(e)

def insert_health_data(conn, data):
    """
    Create a new health data entry
    :param conn:
    :param data:
    :return:
    """
    sql = ''' INSERT INTO health_data(date,weight,sleep,mood,stress,exercise)
              VALUES(?,?,?,?,?,?) '''
    cur = conn.cursor()
    cur.execute(sql, data)
    conn.commit()
    return cur.lastrowid

def get_health_data(conn, start_date, end_date):
    """
    Query health data by date range
    :param conn: the Connection object
    :param start_date:
    :param end_date:
    :return:
    """
    cur = conn.cursor()
    cur.execute("SELECT * FROM health_data WHERE date BETWEEN ? AND ?", (start_date, end_date))

    rows = cur.fetchall()
    return rows

def get_all_health_data(conn):
    """
    Query all health data
    :param conn: the Connection object
    :return:
    """
    cur = conn.cursor()
    cur.execute("SELECT * FROM health_data")

    rows = cur.fetchall()
    return rows

def setup_database():
    conn = create_connection()
    if conn is not None:
        create_table(conn)
        conn.close()
    else:
        print("Error! cannot create the database connection.")

if __name__ == '__main__':
    setup_database()
