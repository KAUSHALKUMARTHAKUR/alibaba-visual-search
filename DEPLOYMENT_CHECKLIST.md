# ✅ DEPLOYMENT CHECKLIST & VERIFICATION

## Pre-Launch Verification (5 minutes)

- [ ] Python 3.10+ installed (`python --version`)
- [ ] All files downloaded/extracted
- [ ] Read QUICK_START.md
- [ ] Have a test image ready (JPG/PNG)

---

## Installation Verification

### Step 1: Install Dependencies

**Windows (PowerShell):**
```powershell
cd c:\Users\kaush\Downloads\AlibabaAutomation
pip install -r requirements.txt
```

**Linux/macOS:**
```bash
cd ~/Downloads/AlibabaAutomation
pip install -r requirements.txt
```

**Verify:**
```bash
python -c "import fastapi, torch, transformers, playwright; print('✓ All libraries installed')"
```

- [ ] Dependencies installed successfully

---

### Step 2: Install Playwright Browsers

```bash
playwright install chromium
```

**Output should show:**
```
chromium: 98.0.4758.102 (downloaded to ...)
```

- [ ] Playwright installed and ready

---

### Step 3: Verify Project Structure

Check these files exist:
- [ ] app/main.py
- [ ] app/config.py
- [ ] app/api/upload.py
- [ ] app/services/image_similarity.py
- [ ] app/services/alibaba_search.py
- [ ] app/services/ranking.py
- [ ] app/utils/image_utils.py
- [ ] requirements.txt
- [ ] README.md

---

## Launch Verification

### Option 1: Using Batch Script (Windows)

```batch
.\start.bat
```

**Expected Output:**
```
[1/4] Checking Python version...
Python 3.10.x

[2/4] Installing dependencies...
(runs quietly)

[3/4] Installing Playwright browsers...
(runs quietly)

[4/4] Starting FastAPI server...
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

- [ ] Server started successfully

### Option 2: Manual Launch

```bash
uvicorn app.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

- [ ] Server started successfully

---

## Functional Verification

### Test 1: Health Check

**In new terminal:**
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "message": "Alibaba Image Search MVP is running"
}
```

- [ ] Health check passes

---

### Test 2: API Documentation

**In browser, visit:**
```
http://localhost:8000/docs
```

**Should see:**
- [ ] Swagger UI with endpoints
- [ ] POST /api/search endpoint
- [ ] Try it out button
- [ ] Schema definitions

**Alternative:**
```
http://localhost:8000/redoc
```

- [ ] API documentation loads

---

### Test 3: Image Upload & Search

#### Option A: Using Swagger UI (Browser)
1. Go to http://localhost:8000/docs
2. Find POST /api/search endpoint
3. Click "Try it out"
4. Click "Choose File"
5. Select a JPG or PNG image
6. Click "Execute"

#### Option B: Using cURL
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@test_image.jpg"
```

#### Option C: Using Python Script
```bash
python test_api.py
```

**Expected Response:**
```json
{
  "status": "success",
  "message": "Found 25 product matches",
  "total_results": 25,
  "results": [
    {
      "rank": 1,
      "title": "Product Title",
      "supplier": "Supplier Name",
      "price": "$X.XX - $X.XX",
      "relevance_score": 0.89,
      "product_url": "https://www.alibaba.com/...",
      "image_url": "https://..."
    },
    ...
  ]
}
```

**Verification:**
- [ ] HTTP 200 status code
- [ ] "status": "success"
- [ ] 20-30 products returned
- [ ] Each product has rank, title, supplier, price, relevance_score, URLs
- [ ] Relevance scores between 0.0 and 1.0
- [ ] Results ranked by relevance (descending)

---

### Test 4: Verify File Saving

**Check uploaded images:**
```bash
# Windows PowerShell
Get-ChildItem uploads/

# Linux/macOS
ls -la uploads/
```

**Should see:**
- [ ] New image files with timestamp names
- [ ] Files have format: `YYYYMMDD_HHMMSS_XXXXXXXX.jpg`

---

### Test 5: Check Server Logs

**In server terminal, verify you see:**
```
INFO:     POST /api/search
INFO:     Processing image upload: test_image.jpg
INFO:     Image saved to: uploads/20240203_120530_a1b2c3d4.jpg
INFO:     Extracting image embedding...
INFO:     Starting Alibaba search...
INFO:     Ranking 25 results...
INFO:     Returning 25 results to user
```

- [ ] Full pipeline logged

---

## Performance Verification

### Timing Checks

**First Run:**
- [ ] CLIP model downloads (5-10 minutes)
- [ ] Total time to response: 30-40 seconds

**Subsequent Runs:**
- [ ] Model already cached
- [ ] Total time to response: 15-25 seconds

---

## Error Handling Verification

### Test with Invalid File

```bash
curl -X POST "http://localhost:8000/api/search" \
  -F "file=@document.pdf"
```

**Expected:**
```json
{
  "detail": "Invalid file type. Please upload an image (JPEG, PNG, etc.)"
}
```

- [ ] File type validation works

---

### Test with Large File

Create a 100MB file and upload it.

**Expected:**
```json
{
  "detail": "File size exceeds maximum of 50.0MB"
}
```

- [ ] File size validation works

---

### Test Server Restart

1. Stop server (Ctrl+C)
2. Restart server
3. Re-run health check
4. Re-run search with image

**Expected:**
- [ ] Server restarts cleanly
- [ ] No errors on startup
- [ ] Search works after restart

---

## Configuration Verification

### Verify Settings

Open `app/config.py` and confirm:

- [ ] SERVER_PORT = 8000
- [ ] MAX_RESULTS = 30
- [ ] BROWSER_HEADLESS = False (for debugging)
- [ ] CLIP_MODEL_NAME is set

---

## Documentation Verification

- [ ] README.md exists and is readable
- [ ] QUICK_START.md has clear instructions
- [ ] EXAMPLES.md has working code samples
- [ ] PROJECT_STRUCTURE.md describes all files
- [ ] SUMMARY.md explains the project

---

## Final Checklist

### Before Declaring Success

- [ ] ✅ Server starts without errors
- [ ] ✅ Health check responds (200 OK)
- [ ] ✅ API documentation loads
- [ ] ✅ Image upload works
- [ ] ✅ Alibaba search executes
- [ ] ✅ Results returned (20-30 products)
- [ ] ✅ Each result has all required fields
- [ ] ✅ Relevance scores are reasonable (0.0-1.0)
- [ ] ✅ Files saved to uploads/ folder
- [ ] ✅ Error handling works correctly
- [ ] ✅ Logs show full pipeline execution
- [ ] ✅ Documentation is complete

---

## Common Issues & Fixes

### "ModuleNotFoundError: No module named 'fastapi'"

**Fix:**
```bash
pip install -r requirements.txt --upgrade
```

---

### "Port 8000 already in use"

**Fix:**
```bash
uvicorn app.main:app --port 8001
```

---

### "Connection refused" when uploading

**Fix:**
1. Ensure server is running: `uvicorn app.main:app --reload`
2. Check port: `http://localhost:8000/health`
3. Check firewall settings

---

### "CLIP model download stuck"

**Normal!** First download is ~1GB and takes 5-10 minutes.

---

### "Browser window won't open"

**Fix:** Change in `app/config.py`:
```python
BROWSER_HEADLESS = False  # Ensure this is False
```

---

### "Playwright browsers not found"

**Fix:**
```bash
playwright install chromium
```

---

## Success Criteria

You've successfully deployed if:

1. ✅ Server runs without crashing
2. ✅ Health endpoint responds
3. ✅ Image upload works with test image
4. ✅ Alibaba search executes (see browser window)
5. ✅ 20-30 product results returned
6. ✅ Each result has required fields
7. ✅ Results ranked by relevance score
8. ✅ Images saved to uploads/ folder
9. ✅ No critical errors in logs
10. ✅ API documentation accessible

---

## Post-Deployment Steps

### Step 1: Test with Various Images

Upload at least 3 different product images:
- [ ] Electronic device
- [ ] Furniture/home item
- [ ] Textile/apparel

Verify results make sense for each.

---

### Step 2: Review API Response Format

```bash
curl http://localhost:8000/api/search \
  -F "file=@image.jpg" | python -m json.tool
```

Verify JSON structure matches expected format.

---

### Step 3: Monitor Logs

Watch server logs for patterns:
- [ ] Typical response time
- [ ] Error frequency
- [ ] Memory usage

---

### Step 4: Review Documentation

- [ ] Skim README.md
- [ ] Check EXAMPLES.md for your use case
- [ ] Note any configuration changes needed

---

### Step 5: Plan Customization

Based on EXAMPLES.md, plan:
- [ ] Integration method (Python, Node.js, etc.)
- [ ] Batch processing strategy (if needed)
- [ ] Output format requirements
- [ ] Result filtering criteria

---

## Troubleshooting Command Reference

```bash
# Check server is running
curl http://localhost:8000/health

# Test with image
curl -X POST "http://localhost:8000/api/search" \
  -F "file=@image.jpg" | python -m json.tool

# Check logs in real-time
# (Keep server terminal visible)

# Stop server
Ctrl+C

# Restart server
uvicorn app.main:app --reload

# Clear cache (if issues persist)
rm -rf ~/.cache/huggingface/
pip cache purge

# Verify installation
python -c "
import fastapi
import transformers
import torch
import playwright
print('FastAPI:', fastapi.__version__)
print('Transformers:', transformers.__version__)
print('PyTorch:', torch.__version__)
print('Playwright: Installed')
"
```

---

## Support Resources

| Issue | Resource |
|-------|----------|
| How to use API | EXAMPLES.md |
| Server won't start | README.md → Troubleshooting |
| API doesn't respond | QUICK_START.md |
| Slow performance | README.md → Performance Notes |
| Configuration | app/config.py comments |
| File locations | PROJECT_STRUCTURE.md |

---

## Sign-Off

Once all checks are complete, the system is **READY FOR USE**.

**Date:** ________________  
**Verified By:** ________________  
**Status:** ✅ OPERATIONAL  

---

**Congratulations! Your Alibaba Image Search MVP is live!** 🚀
