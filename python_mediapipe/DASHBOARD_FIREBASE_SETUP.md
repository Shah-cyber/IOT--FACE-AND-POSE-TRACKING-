# Firebase Web Configuration Setup

To enable real-time dashboard sync, you need to add your Firebase Web API credentials.

## Getting Firebase Web API Key

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project: **ai-poseture-validator**
3. Click the gear icon ⚙️ next to "Project Overview"
4. Select "Project Settings"
5. Scroll down to "Your apps" section
6. If you don't have a web app, click "Add app" and select the web icon (</>)
7. Copy the `firebaseConfig` object

## Update server.py

Replace the placeholder values in the `/api/firebase_config` route with your actual values:

```python
web_config = {
    "apiKey": "YOUR_API_KEY_HERE",  # From Firebase Console
    "authDomain": "ai-poseture-validator.firebaseapp.com",
    "projectId": "ai-poseture-validator",
    "storageBucket": "ai-poseture-validator.appspot.com",
    "messagingSenderId": "YOUR_SENDER_ID",  # From Firebase Console
    "appId": "YOUR_APP_ID"  # From Firebase Console
}
```

## Alternative: Create firebase-web-config.json

You can also create a separate file for web config:

**firebase-web-config.json**:
```json
{
  "apiKey": "YOUR_API_KEY",
  "authDomain": "ai-poseture-validator.firebaseapp.com",
  "projectId": "ai-poseture-validator",
  "storageBucket": "ai-poseture-validator.appspot.com",
  "messagingSenderId": "YOUR_SENDER_ID",
  "appId": "YOUR_APP_ID"
}
```

Then update the server route to read from this file instead.

## For now (Testing Mode)

The dashboard will work with the fallback REST API mode if Firebase web config is not set up.
You can test it immediately and add Firebase credentials later for real-time updates.
