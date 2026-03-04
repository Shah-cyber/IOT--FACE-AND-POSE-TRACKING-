# How to Get Firebase Web API Key

## Quick Steps

1. **Open Firebase Console**: https://console.firebase.google.com/
2. **Select your project**: `ai-poseture-validator` (or `ai-posture-validator`)
3. **Click the gear icon ⚙️** next to "Project Overview" (top left)
4. **Select "Project settings"**
5. **Scroll down** to "Your apps" section
6. **Look for a web app** (</> icon)
   - If you don't have one, click "Add app" → Select Web icon (</>)
   - Give it a name like "Fitness Dashboard"
   - Click "Register app"
7. **Copy the `firebaseConfig` object**

## What You'll See

```javascript
const firebaseConfig = {
  apiKey: "AIza...",  // ← Copy this
  authDomain: "ai-poseture-validator.firebaseapp.com",
  projectId: "ai-poseture-validator",
  storageBucket: "ai-poseture-validator.appspot.com",
  messagingSenderId: "123456789",  // ← Copy this
  appId: "1:123456789:web:abc123"  // ← Copy this
};
```

## After You Get It

Once you have these values, I'll update `server.py` with them!
