"""
Quick test script to verify Firebase setup.
Run this to check if Firebase is configured correctly.
"""

import sys
import os

print("=" * 60)
print("🔥 Firebase Setup Test")
print("=" * 60)
print()

# Test 1: Check if firebase_storage module exists
print("1. Checking firebase_storage module...")
try:
    from firebase_storage import init_firebase, load_history, save_history
    print("   ✅ firebase_storage module found")
except ImportError as e:
    print(f"   ❌ firebase_storage module not found: {e}")
    sys.exit(1)

# Test 2: Check if Firebase Admin SDK is installed
print("\n2. Checking Firebase Admin SDK...")
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    print("   ✅ firebase-admin package installed")
except ImportError:
    print("   ⚠️  firebase-admin package not installed")
    print("   Run: pip install firebase-admin")
    print("   Continuing with JSON fallback...")

# Test 3: Check if config file exists
print("\n3. Checking Firebase config file...")
config_file = "firebase_config.json"
if os.path.exists(config_file):
    print(f"   ✅ {config_file} found")
    try:
        import json
        with open(config_file, 'r') as f:
            config = json.load(f)
            if "project_id" in config and "private_key" in config:
                print(f"   ✅ Config file is valid (project: {config.get('project_id', 'unknown')})")
            else:
                print("   ⚠️  Config file missing required fields")
    except Exception as e:
        print(f"   ❌ Config file is invalid: {e}")
else:
    print(f"   ⚠️  {config_file} not found")
    print("   Firebase will use JSON fallback")

# Test 4: Try to initialize Firebase
print("\n4. Testing Firebase initialization...")
try:
    success = init_firebase()
    if success:
        print("   ✅ Firebase initialized successfully!")
    else:
        print("   ⚠️  Firebase not initialized (will use JSON fallback)")
except Exception as e:
    print(f"   ❌ Firebase initialization failed: {e}")

# Test 5: Test loading history
print("\n5. Testing history load...")
try:
    history = load_history()
    print(f"   ✅ Loaded {len(history)} history entries")
    if len(history) > 0:
        print(f"   📊 Latest entry: {history[0].get('exercise', 'Unknown')} on {history[0].get('date', 'Unknown')}")
except Exception as e:
    print(f"   ❌ Error loading history: {e}")

# Test 6: Test saving (optional - creates a test entry)
print("\n6. Testing history save (test entry)...")
try:
    test_entry = {
        "date": "2026-01-24 00:00:00",
        "exercise": "test_exercise",
        "sets": 1,
        "reps_per_set": 1,
        "total_reps": 1,
        "avg_hr": 0,
        "avg_spo2": 0
    }
    save_history(test_entry)
    print("   ✅ Test entry saved successfully!")
    print("   ⚠️  Note: A test entry was added. You can delete it from Firebase Console if needed.")
except Exception as e:
    print(f"   ❌ Error saving history: {e}")

print("\n" + "=" * 60)
print("✅ Test Complete!")
print("=" * 60)
print("\nNext steps:")
print("1. If Firebase is working: Your data will be stored in Firebase Firestore")
print("2. If using JSON fallback: Data will be stored in history.json")
print("3. Check Firebase Console to verify data is being saved")
print()
