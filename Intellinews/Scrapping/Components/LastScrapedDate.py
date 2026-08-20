from datetime import datetime, timedelta
import pyodbc
from Intellinews.Config.db_config import create_connection

def Last_scraped_date(base_url):
    conn = None
    try:
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute(""" 
            SELECT MAX(Date) 
            FROM News 
            WHERE NSid = ( SELECT NSid FROM NewsSites WHERE link = ?)
        """, base_url)

        last_scraped_date = cursor.fetchone()[0]

        if last_scraped_date:
            # If it's already datetime.date or datetime.datetime, convert to datetime
            cutoff_date = datetime.combine(last_scraped_date, datetime.min.time())
        else:
            cutoff_date = datetime.now() - timedelta(days=1)

        return cutoff_date

    except pyodbc.Error as e:
        print(f"Database error: {e}")
        return datetime.now() - timedelta(days=1)

    except Exception as e:
        print(f"Unexpected error: {e}")
        return datetime.now() - timedelta(days=1)

    finally:
        if conn:
            conn.close()
 # print(Last_scraped_date("https://tribune.com.pk/"))