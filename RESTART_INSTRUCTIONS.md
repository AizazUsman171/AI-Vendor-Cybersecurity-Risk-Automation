# How to Restart Your Flask Application on the Server

## Current Situation:
- All 339 questions are failing validation
- No error messages are showing in logs
- Updated code with debug logging is not running yet

## Steps to Fix:

### 1. SSH into your server:
```bash
ssh root@ubuntu-4gb-nbg1-2
```

### 2. Navigate to your project directory:
```bash
cd ~/perplexity-data-analysis
```

### 3. Find and kill the running Flask process:

**Option A: If running with screen**
```bash
# List all screen sessions
screen -ls

# Kill the session running test_per_aizaz.py
screen -S [session_name] -X quit
```

**Option B: If running directly**
```bash
# Find the process
ps aux | grep test_per_aizaz.py

# Kill it (replace PID with actual process ID)
kill -9 <PID>
```

**Option C: Use your /del endpoint**
```bash
curl "http://127.0.0.1:5002/del?filename=test_per_aizaz.py"
```

### 4. Upload the updated test_per_aizaz.py file to the server:
```bash
# From your local machine (Windows), use SCP or SFTP
scp E:\Adana\perplexity-data-analysis\test_per_aizaz.py root@49.13.232.50:~/perplexity-data-analysis/
```

### 5. Start the Flask app again:
```bash
# In a screen session
screen -S flask_app
python test_per_aizaz.py

# Or in background with nohup
nohup python test_per_aizaz.py > flask_output.log 2>&1 &
```

### 6. Test again and check logs:

**If using screen:**
- Detach from screen: `Ctrl+A`, then `D`
- View logs: `screen -r flask_app`

**If using nohup:**
```bash
tail -f flask_output.log
```

## What You Should See in New Logs:

After restarting with the updated code, you should see:

```
Raw API response for question 'Does your organization...'...
✅ Valid response for '...': DC='Security', Desc='Our organization implements...'
```

OR

```
❌ Invalid response - DC: 'Yes' (in choices: False), Desc: 'Our organization...'
   Choices were: ['Security', 'Compliance', 'Risk Management', 'N/A']
```

OR

```
❌ ERROR: PPLX_API_KEY not found in environment variables!
```

OR

```
API returned status code 429: Rate limit exceeded
```

This will tell us **exactly why all questions are failing**!

## Quick Diagnostic Commands:

```bash
# Check if process is running
ps aux | grep test_per_aizaz.py

# Check which port is listening
netstat -tulpn | grep 5002

# Test the endpoint
curl -X POST http://127.0.0.1:5002/cdd -H "Content-Type: application/json" -d '{...}'
```

## Alternative: Test API Directly First

Before restarting the full app, test the Perplexity API:

```bash
cd ~/perplexity-data-analysis
python test_perplexity_api.py
```

This will show you if the API key is working at all.
