import psycopg2

# Connect to the PostgreSQL database
conn = psycopg2.connect(
    "dbname=your_database user=your_username password=your_password host=localhost"
)
cur = conn.cursor()

# Execute the script to drop all tables
cur.execute(
    """
DO $$ DECLARE
    r RECORD;
BEGIN
    FOR r IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public') LOOP
        EXECUTE 'DROP TABLE IF EXISTS ' || quote_ident(r.tablename) || ' CASCADE';
    END LOOP;
END $$;
"""
)

# Commit changes and close the connection
conn.commit()
cur.close()
conn.close()
