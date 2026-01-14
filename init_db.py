from db_connection import init_database

if __name__ == "__main__":
    print("Initializing database...")
    if init_database():
        print("Database initialized successfully!")
    else:
        print("Failed to initialize database. Please check MySQL connection and credentials.")
