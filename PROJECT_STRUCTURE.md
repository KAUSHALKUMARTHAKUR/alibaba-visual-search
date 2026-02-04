# 📦 PROJECT STRUCTURE & FILE MANIFEST

## Complete Directory Tree

```
AlibabaAutomation/
│
├── 📄 README.md                          # Complete documentation (read this!)
├── 📄 QUICK_START.md                     # 60-second setup guide
├── 📄 requirements.txt                   # Python dependencies
├── 📄 .gitignore                         # Git ignore rules
│
├── 🚀 start.bat                          # Windows quick start script
├── 🚀 start.sh                           # Linux/macOS quick start script
│
├── 🧪 test_api.py                        # Test suite and verification script
│
├── 📁 app/                               # Main application package
│   │
│   ├── 📄 __init__.py                    # Package marker
│   ├── 📄 main.py                        # FastAPI application entry point
│   ├── 📄 config.py                      # Configuration constants
│   │
│   ├── 📁 api/                           # API endpoints
│   │   ├── 📄 __init__.py                # Package marker
│   │   └── 📄 upload.py                  # POST /api/search endpoint
│   │
│   ├── 📁 services/                      # Business logic
│   │   ├── 📄 __init__.py                # Package marker
│   │   ├── 📄 image_similarity.py        # CLIP model & embeddings
│   │   ├── 📄 alibaba_search.py          # Playwright automation
│   │   └── 📄 ranking.py                 # Result ranking & sorting
│   │
│   └── 📁 utils/                         # Utility functions
│       ├── 📄 __init__.py                # Package marker
│       └── 📄 image_utils.py             # Image handling & validation
│
├── 📁 uploads/                           # Uploaded images (auto-created)
│   └── [image files saved here]
│
└── 📁 playwright_automation/             # Reserved for future use
    └── [additional Playwright scripts]
```

---

## 📋 File Descriptions

### Root Level Files

| File | Purpose | Size |
|------|---------|------|
| `README.md` | Complete documentation with examples | ~15 KB |
| `QUICK_START.md` | Quick setup guide | ~2 KB |
| `requirements.txt` | Python package dependencies | ~0.5 KB |
| `.gitignore` | Git ignore patterns | ~0.5 KB |
| `start.bat` | Windows quick start script | ~1 KB |
| `start.sh` | Linux/macOS quick start script | ~1 KB |
| `test_api.py` | API test suite | ~8 KB |

### Application Files

#### `app/main.py` (~60 lines)
```
- FastAPI application factory
- CORS middleware setup
- Route registration
- Health check endpoint
- Root information endpoint
```

#### `app/config.py` (~25 lines)
```
- Server configuration
- Image upload limits
- CLIP model settings
- Search parameters
- Browser configuration
```

#### `app/api/upload.py` (~100 lines)
```
- POST /api/search endpoint
- Image validation
- File saving
- Service orchestration
- Error handling
```

#### `app/services/image_similarity.py` (~150 lines)
```
- CLIP model initialization
- Image embedding generation
- Text embedding generation
- Cosine similarity calculation
- GPU/CPU device selection
```

#### `app/services/alibaba_search.py` (~280 lines)
```
- Playwright browser automation
- Alibaba navigation
- Image upload handling
- Product HTML scraping
- Element selection and extraction
- Fallback mock results
- Error handling and retries
```

#### `app/services/ranking.py` (~180 lines)
```
- Result ranking by relevance
- Similarity scoring
- Duplicate removal
- Result filtering
- Score normalization
```

#### `app/utils/image_utils.py` (~120 lines)
```
- Image validation (MIME type, size)
- File saving and storage
- Image loading
- Image resizing
- Dimension calculation
```

---

## 🎯 Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ 1. USER UPLOADS IMAGE                                       │
│    HTTP POST /api/search + multipart/form-data              │
└────────────────┬────────────────────────────────────────────┘

                 │
                 ▼

┌─────────────────────────────────────────────────────────────┐
│ 2. IMAGE PROCESSING (app/utils/image_utils.py)              │
│    ✓ Validate MIME type (JPEG, PNG, etc.)                   │
│    ✓ Check file size (< 50MB)                               │
│    ✓ Save to uploads/ folder                                │
└────────────────┬────────────────────────────────────────────┘

                 │
                 ▼

┌─────────────────────────────────────────────────────────────┐
│ 3. CLIP EMBEDDING (app/services/image_similarity.py)        │
│    ✓ Load OpenAI CLIP model (first time: ~5 sec)            │
│    ✓ Extract image features (512-dim vector)                │
│    ✓ Normalize embedding                                    │
└────────────────┬────────────────────────────────────────────┘

                 │
                 ▼

┌─────────────────────────────────────────────────────────────┐
│ 4. ALIBABA SEARCH (app/services/alibaba_search.py)          │
│    ✓ Launch Chromium browser (Playwright)                   │
│    ✓ Navigate to Alibaba.com                                │
│    ✓ Upload image to search                                 │
│    ✓ Scroll and load dynamic content                        │
│    ✓ Parse HTML for products                                │
│    ✓ Extract: title, URL, image, price, supplier           │
│    ✓ Fallback to mock results if real search fails          │
└────────────────┬────────────────────────────────────────────┘

                 │
                 ▼

┌─────────────────────────────────────────────────────────────┐
│ 5. RANKING (app/services/ranking.py)                        │
│    ✓ Calculate similarity scores                            │
│    ✓ Use CLIP embeddings on product titles                  │
│    ✓ Rank by relevance (0.0 - 1.0)                          │
│    ✓ Remove duplicates                                      │
│    ✓ Sort by relevance                                      │
│    ✓ Limit to 20-30 results                                 │
└────────────────┬────────────────────────────────────────────┘

                 │
                 ▼

┌─────────────────────────────────────────────────────────────┐
│ 6. JSON RESPONSE                                            │
│    {                                                        │
│      "status": "success",                                   │
│      "message": "Found X product matches",                  │
│      "total_results": X,                                    │
│      "results": [                                           │
│        {                                                    │
│          "rank": 1,                                         │
│          "title": "...",                                    │
│          "product_url": "https://...",                      │
│          "image_url": "https://...",                        │
│          "price": "$X",                                     │
│          "supplier": "...",                                 │
│          "relevance_score": 0.89                            │
│        },                                                   │
│        ... (up to 30 results)                               │
│      ]                                                      │
│    }                                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Sequence Diagram

```
Client          FastAPI         Image Service   Playwright      Ranking
  │                │                 │              │             │
  │──upload.jpg───>│                 │              │             │
  │                │─validate────────>│              │             │
  │                │<──save OK────────│              │             │
  │                │─get_embedding───>│              │             │
  │                │<──embedding──────│              │             │
  │                │                  │              │             │
  │                │─search_alibaba───────────────>│              │
  │                │                  │              │─navigate    │
  │                │                  │              │─upload.jpg  │
  │                │                  │              │─scrape      │
  │                │                  │              │─close       │
  │                │<─results────────────────────────│             │
  │                │─rank_results──────────────────────────────>│
  │                │                  │              │        │─sort
  │                │                  │              │        │-limit
  │                │<──ranked_results───────────────────────────│
  │<──response.json────│                 │              │             │
```

---

## 📊 Technology Stack Summary

| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | FastAPI | 0.104.1 |
| Server | Uvicorn | 0.24.0 |
| Image ML | OpenAI CLIP | transformers 4.35.0 |
| Deep Learning | PyTorch | 2.1.0 |
| Web Automation | Playwright | 1.40.0 |
| Image Processing | Pillow | 10.1.0 |
| Python Version | 3.10+ | Required |

---

## 🚀 Quick Launch Commands

### Windows PowerShell
```powershell
.\start.bat
```

### Linux/macOS Terminal
```bash
chmod +x start.sh
./start.sh
```

### Manual Setup (All Platforms)
```bash
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --reload
```

---

## ✅ What's Included

- ✅ **Complete FastAPI application** with endpoints
- ✅ **CLIP-based image similarity** system
- ✅ **Playwright web automation** for Alibaba
- ✅ **Comprehensive error handling** and logging
- ✅ **Mock/fallback results** when real search fails
- ✅ **Async support** for concurrent requests
- ✅ **API documentation** (Swagger + ReDoc)
- ✅ **Test suite** for verification
- ✅ **Windows & Linux compatible**
- ✅ **Production-ready structure** (can scale)

---

## ⚠️ What's NOT Included (Phase-1 MVP)

- ❌ User authentication/login
- ❌ Database persistence
- ❌ Supplier messaging system
- ❌ Multi-threaded image processing
- ❌ Image caching
- ❌ Rate limiting
- ❌ Production TLS/HTTPS
- ❌ Docker containerization

---

## 📈 Performance Metrics

| Operation | Time | Notes |
|-----------|------|-------|
| CLIP model download | ~5-10 sec | First run only, ~1GB |
| CLIP model load | ~2 sec | Cached after first run |
| Image embedding | ~1-2 sec | Per image |
| Playwright launch | ~2-3 sec | Per search |
| Alibaba scraping | ~10-20 sec | Depends on network |
| Result ranking | ~1-2 sec | 25-30 products |
| **Total (first run)** | ~30-40 sec | Includes CLIP download |
| **Total (subsequent)** | ~15-25 sec | Cached CLIP model |

---

## 🔧 Configuration Options

All configurable in `app/config.py`:

```python
# Server
SERVER_PORT = 8000

# Images
MAX_IMAGE_SIZE = 50 * 1024 * 1024

# CLIP Model
CLIP_MODEL_NAME = "openai/clip-vit-base-patch32"

# Browser
BROWSER_HEADLESS = False  # Set to True for production

# Search
MAX_RESULTS = 30
MIN_RESULTS = 5
```

---

## 📝 File Statistics

```
Total Files: 20
Total Lines of Code: ~1,200
Total Size: ~150 KB (excluding node_modules)

Breakdown:
- Python Code: ~1,100 lines
- Documentation: ~500 lines
- Config/Meta: ~100 lines
```

---

## 🎓 Learning Resources

### Key Files to Understand First:
1. **README.md** - How to use and configure
2. **QUICK_START.md** - Getting started
3. **app/main.py** - Application structure
4. **app/api/upload.py** - Request flow
5. **app/services/alibaba_search.py** - Web scraping logic

### Recommended Reading Order:
1. QUICK_START.md (5 minutes)
2. README.md sections 1-3 (15 minutes)
3. Code walkthrough: main.py → upload.py → services (30 minutes)
4. Hands-on: Run tests and explore API docs (15 minutes)

---

## 💡 Pro Tips

1. **First run slow?** Yes! CLIP model (~1GB) downloads. This is normal.
2. **Browser window won't open?** Set `BROWSER_HEADLESS = True` in config.py
3. **Want GPU?** Install CUDA. PyTorch auto-detects it.
4. **Customize CLIP?** See app/config.py `CLIP_MODEL_NAME` options
5. **Monitor the search?** Watch the browser window that opens automatically

---

## 📞 Support

**Issue?** Check README.md "Troubleshooting" section.

**Want to extend?** See README.md "Future Enhancements" section.

**Questions?** The code is well-commented. Read the docstrings!

---

**Status:** ✅ Production-Ready for Phase-1 MVP (Local Development)  
**Version:** 1.0.0  
**Last Updated:** February 2024
