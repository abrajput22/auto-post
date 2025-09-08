from pymongo import MongoClient
from dotenv import load_dotenv
import os
from datetime import datetime
import urllib.parse

load_dotenv()

# MongoDB configuration variables
MONGODB_USERNAME = os.getenv("MONGODB_USERNAME")
MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD")
DATABASE_NAME = os.getenv("DATABASE_NAME")
REPLIED_COMMENTS_COLLECTION = os.getenv("REPLIED_COMMENTS_COLLECTION")

def get_database():
    """Get MongoDB database connection"""
    try:
        # URL encode username and password
        username = urllib.parse.quote_plus(MONGODB_USERNAME)
        password = urllib.parse.quote_plus(MONGODB_PASSWORD)
        connection_string = f"mongodb+srv://{username}:{password}@cluster0.kvalswb.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
        client = MongoClient(connection_string)
        return client[DATABASE_NAME]
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def save_replied_comment(post_id, comment_id, comment_text, reply_text, commenter_username):
    """Save replied comment to MongoDB"""
    try:
        db = get_database()
        if db is None:
            return False
        
        collection = db[REPLIED_COMMENTS_COLLECTION]
        
        comment_data = {
            "post_id": post_id,
            "comment_id": comment_id,
            "comment_text": comment_text,
            "reply_text": reply_text,
            "commenter_username": commenter_username,
            "replied_at": datetime.utcnow(),
            "status": "success"
        }
        
        result = collection.insert_one(comment_data)
        print(f"Replied comment saved to MongoDB: {result.inserted_id}")
        return True
        
    except Exception as e:
        print(f"Error saving replied comment: {e}")
        return False

def is_comment_replied(comment_id):
    """Check if comment has already been replied to"""
    try:
        db = get_database()
        if db is None:
            return False
        
        collection = db[REPLIED_COMMENTS_COLLECTION]
        
        existing = collection.find_one({"comment_id": comment_id})
        return existing is not None
        
    except Exception as e:
        print(f"Error checking replied comment: {e}")
        return False

def get_replied_comments_count():
    """Get total count of replied comments"""
    try:
        db = get_database()
        if db is None:
            return 0
        
        collection = db[REPLIED_COMMENTS_COLLECTION]
        return collection.count_documents({})
        
    except Exception as e:
        print(f"Error getting replied comments count: {e}")
        return 0



if __name__ == "__main__":
    # Test database connection
    print("Testing MongoDB connection...")
    db = get_database()
    if db:
        print("MongoDB connection successful")
        print(f"Database: {DATABASE_NAME}")
        print(f"Collection: {REPLIED_COMMENTS_COLLECTION}")
        print(f"Total replied comments: {get_replied_comments_count()}")
    else:
        print("MongoDB connection failed")

        