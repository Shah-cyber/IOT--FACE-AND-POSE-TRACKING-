# 🔥 Firebase Setup Guide

This guide will help you set up Firebase Firestore to store workout history data instead of using a local JSON file.

## 📋 Prerequisites

1. A Google account
2. Python 3.12 (already installed)
3. Internet connection

---

## 🚀 Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Add project"** or **"Create a project"**
3. Enter project name (e.g., "iot-workout-tracker")
4. Click **"Continue"**
5. **Disable** Google Analytics (optional, you can enable later)
6. Click **"Create project"**
7. Wait for project creation, then click **"Continue"**

---

## 🔑 Step 2: Create Service Account

1. In Firebase Console, click the **⚙️ Settings icon** (top left)
2. Select **"Project settings"**
3. Go to **"Service accounts"** tab
4. Click **"Generate new private key"**
5. A JSON file will download - this is your service account key
6. **IMPORTANT:** Keep this file secure! Don't commit it to Git.

---

## 📁 Step 3: Configure Your Project

1. **Rename the downloaded JSON file** to `firebase_config.json`
2. **Move it** to your project directory:
   ```
   python_mediapipe/
   ├── firebase_config.json  ← Place it here
   ├── server.py
   ├── firebase_storage.py
   └── ...
   ```

3. **Verify the file structure** - `firebase_config.json` should contain:
   ```json
   {
     "type": "service_account",
     "project_id": "your-project-id",
     "private_key_id": "...",
     "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
     "client_email": "...",
     ...
   }
   ```

---

## 📦 Step 4: Install Firebase Admin SDK

Open terminal in your project directory and run:

```bash
# Activate your virtual environment first
venv_312\Scripts\activate

# Install Firebase Admin SDK
pip install firebase-admin
```

**Or if using system Python:**
```bash
pip install firebase-admin
```

---

## ✅ Step 5: Enable Firestore Database

1. In Firebase Console, go to **"Build" → "Firestore Database"**
2. Click **"Create database"**
3. Choose **"Start in test mode"** (for development)
4. Select a **location** (choose closest to you)
5. Click **"Enable"**

**Security Rules (for test mode):**
```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /{document=**} {
      allow read, write: if request.time < timestamp.date(2026, 12, 31);
    }
  }
}
```

> ⚠️ **Note:** Test mode allows read/write for 30 days. For production, set up proper authentication rules.

---

## 🧪 Step 6: Test the Setup

1. **Start your server:**
   ```bash
   venv_312\Scripts\python.exe server.py
   ```

2. **Check the console output:**
   - ✅ `Firebase initialized successfully!` = Working!
   - ⚠️ `Firebase config file not found` = Check file location
   - ❌ `Firebase initialization error` = Check credentials

3. **Test saving a session:**
   - Run a workout session
   - Check Firebase Console → Firestore Database
   - You should see a `workout_history` collection with documents

---

## 🔍 Step 7: Verify Data in Firebase

1. Go to Firebase Console → **Firestore Database**
2. You should see a collection named **`workout_history`**
3. Each document represents a workout session
4. Click on a document to see the data:
   - `date`: Session timestamp
   - `exercise`: Exercise type
   - `sets`: Number of sets
   - `reps_per_set`: Reps per set
   - `total_reps`: Total repetitions
   - `avg_hr`: Average heart rate
   - `avg_spo2`: Average SpO2

---

## 🔄 How It Works

### Automatic Fallback System

The system uses a **smart fallback mechanism**:

1. **Primary:** Firebase Firestore (if configured)
2. **Fallback:** Local JSON file (`history.json`)

**If Firebase is not configured:**
- System automatically uses JSON file storage
- No errors, seamless operation
- You can set up Firebase later

**If Firebase is configured:**
- Data is saved to Firebase
- JSON file is also updated as backup
- Data is loaded from Firebase (faster, cloud-synced)

---

## 🛠️ Troubleshooting

### Issue: "Firebase Admin SDK not installed"
**Solution:**
```bash
pip install firebase-admin
```

### Issue: "Firebase config file not found"
**Solution:**
- Check file name is exactly `firebase_config.json`
- Check file is in `python_mediapipe/` directory
- Check file has valid JSON format

### Issue: "Permission denied" errors
**Solution:**
- Verify service account has Firestore permissions
- Check Firestore security rules allow read/write
- Regenerate service account key if needed

### Issue: "ModuleNotFoundError: firebase_admin"
**Solution:**
- Make sure you're using the correct virtual environment
- Run: `pip install firebase-admin` in your venv

---

## 📊 Data Structure

Each workout session is stored as a Firestore document:

```json
{
  "date": "2026-01-24 16:13:35",
  "exercise": "bicep_curl",
  "sets": 2,
  "reps_per_set": 10,
  "total_reps": 20,
  "avg_hr": 75,
  "avg_spo2": 98,
  "timestamp": "2026-01-24T16:13:35Z"
}
```

---

## 🔐 Security Best Practices

1. **Never commit `firebase_config.json` to Git**
   - Add to `.gitignore`:
     ```
     firebase_config.json
     ```

2. **Use environment variables** (optional, advanced):
   - Store credentials as environment variables
   - Load them programmatically

3. **Set up proper Firestore rules** for production:
   - Require user authentication
   - Limit access to user's own data

---

## 🎯 Next Steps

After Firebase is set up:

1. ✅ Data is automatically synced to cloud
2. ✅ Accessible from anywhere
3. ✅ Can be integrated with Flutter app
4. ✅ Real-time updates possible
5. ✅ Backup and recovery built-in

---

## 📞 Need Help?

If you encounter issues:
1. Check console output for error messages
2. Verify Firebase project is active
3. Check service account key is valid
4. Ensure Firestore is enabled in Firebase Console

---

**🎉 You're all set! Your workout history is now stored in Firebase!**
