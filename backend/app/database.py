# Mock Database for the testing application

class MockMySQLDatabase:
    def __init__(self):
        self.users = {}
        self.products = [
            {"id": 1, "name": "Laptop", "price": 999.99, "version": 1},
            {"id": 2, "name": "Smartphone", "price": 499.99, "version": 1},
            {"id": 3, "name": "Headphones", "price": 79.99, "version": 1}
        ]

    def add_user(self, username, password):
        self.users[username] = {
            "username": username,
            "password": password  # Plaintext password (intentional bug RC-W1-17)
        }

    def get_user(self, username):
        return self.users.get(username)

    def fetch_all_products(self):
        return self.products

    def add_product(self, name, price):
        new_id = len(self.products) + 1
        new_prod = {"id": new_id, "name": name, "price": price, "version": 1}
        self.products.append(new_prod)
        return new_prod


class MockMongoDB:
    def __init__(self):
        self.collections = {
            "products": []
        }

    def __getitem__(self, name):
        class Collection:
            def __init__(self, db, name):
                self.db = db
                self.name = name

            def drop(self):
                # Used in RC-W3-09 (full sync drop collection)
                self.db.collections[self.name] = []

            def insert_one(self, doc):
                self.db.collections[self.name].append(doc)

            def find(self):
                return self.db.collections[self.name]
        
        return Collection(self, name)


class MockVectorDB:
    def __init__(self):
        self.documents = [
            {"content": "Coding standards require using CamelCase for classes.", "metadata": {"source": "rules"}},
            {"content": "All API endpoints must return JSON payload.", "metadata": {"source": "rules"}},
            {"content": "Database passwords must be hashed before storage.", "metadata": {"source": "security"}}
        ]

    def search_coding_standard(self, query: str):
        # Used for RC-W7-04
        return self.documents

    def retrieve(self, query: str):
        # Used for RC-W7-06
        return self.documents


mysql_db = MockMySQLDatabase()
mongo_db = MockMongoDB()
vector_db = MockVectorDB()
