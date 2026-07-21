# Chat Endpoint 422/401 Error - Debugging Guide

## Current Status

✅ **Backend Working**: Manual tests confirm the chat endpoint works when:
- Proper JSON body is sent: `{"content": "message"}`
- Token is in Authorization header: `Bearer <token>`
- Content-Type is JSON

❌ **Frontend Issue**: Chat requests from browser are failing with 422 or 401

## Debugging Steps

### Step 1: Verify Token Storage
1. Open your browser DevTools (F12)
2. Go to **Application** tab → **Storage** → **Local Storage** → `http://localhost:5173`
3. Find the key `auth-store`
4. Expand it and verify you see:
```json
{
  "state": {
    "token": "eyJhbGciOi...",
    "refreshToken": "eyJhbGciOi...",
    "user": { ... }
  }
}
```

**If token is NOT there:**
- You're not logged in, or login failed
- Check the **Console** tab for login errors
- Try logging out and logging back in

### Step 2: Check Console Logs
1. Open DevTools → **Console** tab
2. Refresh the page: `Ctrl+R` or `Cmd+R`
3. Try sending a chat message
4. Look for logs with `[API]` or `[Chat]` prefix:

```
[API] Token retrieved from localStorage
[apiStream] Request body: {"content":"..."}
[apiStream] Sending request to: http://localhost:8000/api/v1/chat/message
[apiStream] Authorization header set
[apiStream] Response status: 200
[Chat] Got response, starting to read stream...
```

### Step 3: Network Request Inspector
1. Open DevTools → **Network** tab
2. Send a chat message
3. Find the `message` POST request to `http://localhost:8000/api/v1/chat/message`
4. Click on it and check:

**Request Headers:**
- `Authorization: Bearer <your_token>` ✅
- `Content-Type: application/json` ✅

**Request Body:**
- Should be: `{"content":"your message"}` ✅

**Response:**
- Status should be: `200 OK` or `streaming` ✅
- If you see `401` or `422`, that's the problem

### Step 4: If Response is 401 Unauthorized
This means the token is not being sent or is invalid.

**Check:**
```javascript
// Run this in the console:
JSON.parse(localStorage.getItem('auth-store')).state.token
```

If that returns `null` or `undefined`, the token is not stored.

**Solution:**
1. Log out (if there's a logout button)
2. Log back in
3. Verify `auth-store` is populated in localStorage
4. Try the chat again

### Step 5: If Response is 422 Unprocessable Entity
This means the request body format is wrong.

**Check the response body:**
- Click the response in Network tab
- Look at the `Response` section
- It should show validation error details

Common issue: If you see:
```
{"detail":[{"msg":"Input should be a valid dictionary","loc":["body"]}]}
```

This means the body isn't valid JSON.

## What I Fixed

1. ✅ Added `RefreshTokenRequest` schema to backend for token refresh
2. ✅ Added debug logging to `client.js` to trace token retrieval
3. ✅ Added debug logging to `Chat.jsx` to trace request flow
4. ✅ Verified backend properly handles auth and returns 401 when token is missing
5. ✅ Verified backend properly validates request body and returns 422 for invalid JSON

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | Token not sent | Check localStorage has `auth-store` token |
| 422 Unprocessable Entity | Invalid JSON body | Verify `Content-Type: application/json` is set |
| "Unable to connect to chat service" | Various | Check console logs for exact error |
| No logs appearing | Frontend not reloaded | Hard refresh: `Ctrl+Shift+R` or clear cache |

## Manual Testing (Backend)

If you want to test the backend directly:

```powershell
# Get a valid token from your browser's localStorage
$token = "YOUR_TOKEN_HERE"
$headers = @{
    "Content-Type" = "application/json"
    "Authorization" = "Bearer $token"
}
$body = @{content="explain arrays"} | ConvertTo-Json

Invoke-WebRequest `
  -Uri "http://localhost:8000/api/v1/chat/message" `
  -Method POST `
  -Headers $headers `
  -Body $body `
  -UseBasicParsing
```

This should return 200 OK with streaming data.

## Next Steps

1. Follow the debugging steps above
2. Share the console logs you see (especially any errors)
3. Share the Network request/response details
4. I can then provide a more targeted fix

The detailed logs will show exactly where the request is breaking.
