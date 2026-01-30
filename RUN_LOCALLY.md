# Step-by-Step Guide: Running AEO App Locally

## Prerequisites
- Python 3.10 or higher installed
- Node.js 16+ and npm installed
- OpenAI API Key (already configured)

---

## STEP 1: Navigate to Project Directory

```bash
cd /home/user/fluffy-succotash
```

---

## STEP 2: Set Up Python Backend

### 2.1 Create Virtual Environment
```bash
python3 -m venv venv
```

### 2.2 Activate Virtual Environment

**On Linux/Mac:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` appear in your terminal prompt.

### 2.3 Install Python Dependencies
```bash
pip install -r requirements.txt
```

This will install: FastAPI, Uvicorn, OpenAI, and other dependencies.

---

## STEP 3: Verify Environment Files

Your API key is already configured in `.env` file. Verify it:

```bash
cat .env
```

You should see:
```
OPENAI_API_KEY=sk-proj-... (your API key)
```

---

## STEP 4: Start Backend Server

**Still in the main project directory with venv activated:**

```bash
python -m src.main
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!** The backend is now running.

**Test it:** Open browser to http://localhost:8000/docs

---

## STEP 5: Set Up Frontend (New Terminal)

Open a **NEW terminal window/tab** and run:

### 5.1 Navigate to Frontend Directory
```bash
cd /home/user/fluffy-succotash/frontend
```

### 5.2 Install Frontend Dependencies
```bash
npm install
```

This will install React, Vite, TailwindCSS, and other frontend dependencies.

### 5.3 Verify Frontend Environment
```bash
cat .env
```

Should show:
```
VITE_API_URL=http://localhost:8000/api/v1
```

---

## STEP 6: Start Frontend Development Server

**Still in the frontend directory:**

```bash
npm run dev
```

**Expected Output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**Keep this terminal open too!**

---

## STEP 7: Access the Application

Open your browser and go to:

```
http://localhost:5173
```

You should see the AEO App dashboard!

---

## Testing the Setup

### Quick Test via CLI

Open a **third terminal** and run:

```bash
cd /home/user/fluffy-succotash
source venv/bin/activate
python cli.py quick "Nike" "running shoes"
```

This will test if your OpenAI API key is working.

### Test via Web UI

1. Go to http://localhost:5173
2. Navigate to "Scanner" page
3. Enter:
   - Brand Name: Nike
   - Website: https://nike.com
   - Category: running shoes
4. Click "Start Scan"

---

## Summary: What Should Be Running

You should have **2 terminal windows open**:

### Terminal 1: Backend Server
```bash
cd /home/user/fluffy-succotash
source venv/bin/activate
python -m src.main
```
Running at: http://localhost:8000

### Terminal 2: Frontend Server
```bash
cd /home/user/fluffy-succotash/frontend
npm run dev
```
Running at: http://localhost:5173

---

## Stopping the Application

To stop the servers:

1. Go to each terminal
2. Press `Ctrl + C`
3. Deactivate Python virtual environment: `deactivate`

---

## Troubleshooting

### Issue: "Module not found" error
**Solution:** Make sure virtual environment is activated
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate      # Windows
```

### Issue: "Port already in use"
**Solution:** Kill the process using the port
```bash
# For backend (port 8000)
lsof -ti:8000 | xargs kill -9

# For frontend (port 5173)
lsof -ti:5173 | xargs kill -9
```

### Issue: "OpenAI API error"
**Solution:** Check your API key in `.env` file is correct and has credits

### Issue: Network/403 errors during npm/pip install
**Solution:** Check if you're behind a proxy:
```bash
# Unset proxy
unset HTTP_PROXY HTTPS_PROXY

# Or set proxy if needed
export HTTP_PROXY=http://your-proxy:port
export HTTPS_PROXY=http://your-proxy:port
```

---

## Quick Reference Commands

**Start Backend:**
```bash
cd /home/user/fluffy-succotash
source venv/bin/activate
python -m src.main
```

**Start Frontend:**
```bash
cd /home/user/fluffy-succotash/frontend
npm run dev
```

**Run CLI Scan:**
```bash
cd /home/user/fluffy-succotash
source venv/bin/activate
python cli.py quick "BrandName" "category"
```

---

## Next Steps After Setup

1. **Test the Scanner**: Run a quick scan on a brand
2. **Check API Docs**: Visit http://localhost:8000/docs
3. **Explore Features**: Try all 6 core modules + 10 advanced features
4. **Read Documentation**: See ADVANCED_FEATURES.md

---

**You're all set!** 🚀

Both servers should be running, and you can access the web UI at http://localhost:5173
