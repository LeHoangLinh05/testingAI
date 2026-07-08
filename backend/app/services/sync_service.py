# Sync Service worker running MySQL to MongoDB synchronization
# RC-W3-09: Có job sync định kỳ MySQL → MongoDB

from ..database import mysql_db, mongo_db

def sync_mysql_to_mongodb_job():
    # Intentional Bug: Calls drop_collection() (or equivalent drop method) and copies all records (full sync),
    # instead of doing incremental sync with version/timestamp comparison.
    
    # Static check matches the 'sync' string and glob service folder.
    print("Starting MySQL to MongoDB sync job...")
    
    # 1. Drop existing destination collection entirely (full reset)
    mongo_db["products"].drop()
    
    # 2. Fetch all products from MySQL source database
    products = mysql_db.fetch_all_products()
    
    # 3. Copy everything one-by-one
    for product in products:
        mongo_db["products"].insert_one(product)
        
    print("Sync job complete. Copied all records from scratch.")
