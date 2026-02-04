# QUICK START GUIDE - Alibaba Image Search MVP

## ⚡ 60-Second Setup

### Windows
```bash
# 1. Open PowerShell or CMD in the project folder
# 2. Run:
.\start.bat
```

### Linux / macOS
```bash
# 1. Open Terminal in the project folder
# 2. Run:
chmod +x start.sh
./start.sh
```

---

## 📋 Manual Setup (If Scripts Don't Work)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### Step 2: Start the Server
```bash
uvicorn app.main:app --reload
```

### Step 3: Test the API
Open in browser or use curl:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy", "message": "Alibaba Image Search MVP is running"}
```

---

## 🎯 First Test

### Option 1: Use Interactive API Docs
1. Open: http://localhost:8000/docs
2. Find "POST /api/search" endpoint
3. Click "Try it out"
4. Click "Choose File" and select an image
5. Click "Execute"

### Option 2: Use Python Test Script
```bash
python test_api.py
```

### Option 3: Use cURL
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@your_image.jpg"
```

---

## 📱 What to Expect

When you upload an image:

1. **First run**: ~30-40 seconds (CLIP model downloads ~1GB)
2. **Subsequent runs**: ~15-25 seconds

You'll see in the terminal:
```
INFO:     POST /api/search
INFO:     Processing image upload: image.jpg
INFO:     Extracting image embedding...
INFO:     Starting Alibaba search...
[Browser window opens - shows Alibaba search in progress]
INFO:     Ranking 25 results...
INFO:     Returning 25 results to user
```

Response will include:
- 20-30 products with titles, suppliers, prices
- Direct links to products on Alibaba
- Relevance scores (0.0 - 1.0)

---

## 🔗 Useful URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | API Root |
| http://localhost:8000/health | Health Check |
| http://localhost:8000/docs | Interactive Docs (Swagger) |
| http://localhost:8000/redoc | Alternative Docs (ReDoc) |

---

## ❓ Common Issues

### "ModuleNotFoundError: No module named 'playwright'"
```bash
pip install playwright
playwright install chromium
```

### Port 8000 in use
```bash
# Use different port
uvicorn app.main:app --port 8001
```

### Slow first run
→ This is normal! CLIP model (~1GB) downloads on first use.

### Browser doesn't open
→ Change headless setting in `app/services/alibaba_search.py` line 58

---

## 📚 More Info

See **README.md** for:
- Complete documentation
- Architecture details
- Configuration options
- Troubleshooting
- Code examples

---

## 🎓 Next Steps

1. ✅ Run the app
2. ✅ Test with your own images
3. ✅ Check API responses
4. 📖 Read README.md for customization
5. 🔧 Explore code and modify as needed

---

**Ready to go!** 🚀
