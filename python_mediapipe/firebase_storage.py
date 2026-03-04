"""
Firebase Firestore storage module for workout history.
Falls back to JSON file if Firebase is not configured.
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Optional

# Try to import Firebase
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("⚠️ Firebase Admin SDK not installed. Using JSON file storage.")

# Firebase configuration
FIREBASE_CONFIG_FILE = "firebase_config.json"
HISTORY_FILE = "history.json"  # Fallback storage
COLLECTION_NAME = "workout_history"  # Firestore collection name

# Global Firestore client
db = None
use_firebase = False


def init_firebase():
    """Initialize Firebase Admin SDK."""
    global db, use_firebase
    
    if not FIREBASE_AVAILABLE:
        print("⚠️ Firebase SDK not available. Using JSON file storage.")
        return False
    
    # Check if config file exists
    if not os.path.exists(FIREBASE_CONFIG_FILE):
        print(f"⚠️ Firebase config file '{FIREBASE_CONFIG_FILE}' not found. Using JSON file storage.")
        return False
    
    try:
        # Initialize Firebase Admin SDK (only once)
        if not firebase_admin._apps:
            cred = credentials.Certificate(FIREBASE_CONFIG_FILE)
            firebase_admin.initialize_app(cred)
            print("✅ Firebase initialized successfully!")
        
        db = firestore.client()
        use_firebase = True
        return True
    except Exception as e:
        print(f"❌ Firebase initialization error: {e}")
        print("⚠️ Falling back to JSON file storage.")
        return False


def load_history() -> List[Dict]:
    """Load history from Firebase or JSON file."""
    global use_firebase
    
    # Try Firebase first
    if use_firebase and db:
        try:
            # Query Firestore collection, order by date descending
            docs = db.collection(COLLECTION_NAME).order_by("timestamp", direction=firestore.Query.DESCENDING).stream()
            
            history = []
            for doc in docs:
                data = doc.to_dict()
                # Convert Firestore timestamp to date string for compatibility
                if "timestamp" in data:
                    timestamp = data["timestamp"]
                    # Handle Firestore Timestamp object
                    if hasattr(timestamp, "strftime"):
                        # It's a datetime object (likely timezone-aware UTC)
                        # Convert to local system time
                        data["date"] = timestamp.astimezone().strftime("%Y-%m-%d %H:%M:%S")
                    elif hasattr(timestamp, "seconds"):
                        # It's a Firestore Timestamp
                        from datetime import datetime, timezone
                        # Create UTC datetime
                        dt_utc = datetime.fromtimestamp(timestamp.seconds, tz=timezone.utc)
                        # Convert to local time
                        data["date"] = dt_utc.astimezone().strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        # Already a string or other format
                        data["date"] = str(timestamp)
                    # Remove timestamp field for API consistency
                    del data["timestamp"]
                # Ensure date field exists (fallback)
                if "date" not in data:
                    data["date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                history.append(data)
            
            print(f"✅ Loaded {len(history)} entries from Firebase")
            return history
        except Exception as e:
            print(f"⚠️ Firebase read error: {e}. Falling back to JSON.")
            use_firebase = False
    
    # Fallback to JSON file
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
                print(f"✅ Loaded {len(history)} entries from JSON file")
                return history
        except Exception as e:
            print(f"⚠️ JSON read error: {e}")
            return []
    return []


def save_history(entry: Dict):
    """Save history entry to Firebase or JSON file."""
    global use_firebase
    
    # Try Firebase first
    if use_firebase and db:
        try:
            # Create entry with timestamp for Firebase
            entry_with_timestamp = entry.copy()
            entry_with_timestamp["timestamp"] = firestore.SERVER_TIMESTAMP
            
            # Add document to Firestore
            db.collection(COLLECTION_NAME).add(entry_with_timestamp)
            print(f"✅ Saved entry to Firebase: {entry.get('exercise', 'Unknown')}")
            
            # Also save to JSON as backup
            _save_to_json(entry)
            return
        except Exception as e:
            print(f"⚠️ Firebase write error: {e}. Falling back to JSON.")
            use_firebase = False
    
    # Fallback to JSON file
    _save_to_json(entry)


def _save_to_json(entry: Dict):
    """Internal function to save to JSON file."""
    try:
        history = load_history()
        history.insert(0, entry)  # Add new at start
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
        print(f"✅ Saved entry to JSON file: {entry.get('exercise', 'Unknown')}")
    except Exception as e:
        print(f"❌ JSON write error: {e}")


def delete_history_entry(entry_id: Optional[str] = None, date: Optional[str] = None):
    """Delete a history entry by ID (Firebase) or date (JSON)."""
    global use_firebase
    
    if use_firebase and db and entry_id:
        try:
            db.collection(COLLECTION_NAME).document(entry_id).delete()
            print(f"✅ Deleted entry from Firebase: {entry_id}")
            return True
        except Exception as e:
            print(f"⚠️ Firebase delete error: {e}")
            return False
    
    # JSON fallback - delete by matching date
    if date:
        try:
            history = load_history()
            history = [h for h in history if h.get("date") != date]
            with open(HISTORY_FILE, 'w') as f:
                json.dump(history, f, indent=2)
            print(f"✅ Deleted entry from JSON: {date}")
            return True
        except Exception as e:
            print(f"❌ JSON delete error: {e}")
            return False
    
    return False


# Initialize Firebase on module import
if __name__ != "__main__":
    init_firebase()
