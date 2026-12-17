import os
import json
import uuid
import datetime
from django.conf import settings

_mongo_client = None
_db = None
_fallback_store = None

class MongoCollectionWrapper:
    def __init__(self, collection):
        self._collection = collection

    def find(self, query=None, sort_field=None, reverse=True):
        query = query or {}
        cursor = self._collection.find(query)
        if sort_field:
            direction = -1 if reverse else 1
            cursor = cursor.sort(sort_field, direction)
        return list(cursor)

    def find_one(self, query):
        return self._collection.find_one(query)

    def insert_one(self, doc):
        return self._collection.insert_one(doc)

    def update_one(self, query, update):
        return self._collection.update_one(query, update)

    def count_documents(self, query=None):
        return self._collection.count_documents(query or {})

    def __getattr__(self, name):
        return getattr(self._collection, name)

class JSONFallbackCollection:
    def __init__(self, collection_name, store_path):
        self.collection_name = collection_name
        self.store_path = store_path

    def _load_data(self):
        if not os.path.exists(self.store_path):
            return []
        try:
            with open(self.store_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get(self.collection_name, [])
        except Exception:
            return []

    def _save_data(self, docs):
        all_data = {}
        if os.path.exists(self.store_path):
            try:
                with open(self.store_path, 'r', encoding='utf-8') as f:
                    all_data = json.load(f)
            except Exception:
                all_data = {}
        all_data[self.collection_name] = docs
        with open(self.store_path, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2, default=str)

    def insert_one(self, doc):
        docs = self._load_data()
        if '_id' not in doc:
            doc['_id'] = str(uuid.uuid4())
        doc_copy = json.loads(json.dumps(doc, default=str))
        docs.append(doc_copy)
        self._save_data(docs)
        class Result:
            inserted_id = doc['_id']
        return Result()

    def find_one(self, query):
        docs = self._load_data()
        for doc in docs:
            match = True
            for k, v in query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc
        return None

    def find(self, query=None, sort_field=None, reverse=True):
        docs = self._load_data()
        query = query or {}
        results = []
        for doc in docs:
            match = True
            for k, v in query.items():
                if isinstance(v, dict):

                    if '$ne' in v and doc.get(k) == v['$ne']:
                        match = False; break
                    if '$in' in v and doc.get(k) not in v['$in']:
                        match = False; break
                elif doc.get(k) != v:
                    match = False
                    break
            if match:
                results.append(doc)
        if sort_field:
            results.sort(key=lambda x: str(x.get(sort_field, '')), reverse=reverse)
        return results

    def update_one(self, query, update):
        docs = self._load_data()
        updated_count = 0
        set_values = update.get('$set', {})
        for doc in docs:
            match = True
            for k, v in query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                for sk, sv in set_values.items():
                    doc[sk] = json.loads(json.dumps(sv, default=str))
                updated_count += 1
                break
        if updated_count > 0:
            self._save_data(docs)
        class Result:
            modified_count = updated_count
        return Result()

    def count_documents(self, query=None):
        return len(self.find(query))


class FallbackDB:
    def __init__(self, store_path):
        self.store_path = store_path

    def get_collection(self, name):
        return JSONFallbackCollection(name, self.store_path)

    def __getitem__(self, name):
        return self.get_collection(name)


def get_db():
    global _mongo_client, _db
    if _db is not None:
        return _db

    uri = getattr(settings, 'MONGODB_URI', 'mongodb://localhost:27017/jansetu_db')
    db_name = getattr(settings, 'MONGODB_DB_NAME', 'jansetu_db')

    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=2000)

        client.admin.command('ping')
        _mongo_client = client
        _db = client[db_name]
        print(f"[MongoDB] Connected successfully to {uri}")
        return _db
    except Exception as e:
        print(f"[MongoDB Warning] Could not connect to PyMongo/MongoDB at {uri}: {e}")
        print("[MongoDB Fallback] Using local JSON persistent database store.")
        store_path = str(settings.BASE_DIR / 'local_mongodb_store.json')
        _db = FallbackDB(store_path)
        return _db


def get_collection(collection_name):
    db = get_db()
    if hasattr(db, 'get_collection'):
        return MongoCollectionWrapper(db.get_collection(collection_name))
    return db[collection_name]
