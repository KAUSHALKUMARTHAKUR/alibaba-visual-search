# Alibaba Image Search MVP - Complete Build Guide

## Project Overview

This is a **Phase-1 MVP** that enables:
- ✅ Image upload via HTTP endpoint
- ✅ Image-based search on Alibaba using Playwright
- ✅ Product similarity ranking using CLIP embeddings
- ✅ Returns 20-30 best-fit product/supplier results
- ✅ No authentication required (local MVP only)
- ✅ Windows/Linux compatible

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | FastAPI (Python 3.10+) |
| **Image Similarity** | OpenAI CLIP (Vision-Language Model) |
| **Web Automation** | Playwright (Headless Browser) |
| **Image Processing** | PIL/Pillow |
| **Server** | Uvicorn |

---

## Directory Structure

```
AlibabaAutomation/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── upload.py           # Upload and search endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── image_similarity.py # CLIP embeddings and similarity
│   │   ├── alibaba_search.py   # Playwright automation
│   │   └── ranking.py          # Result ranking and filtering
│   └── utils/
│       ├── __init__.py
│       └── image_utils.py      # Image validation and preprocessing
├── uploads/                    # Uploaded images storage (auto-created)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## Installation & Setup

### Prerequisites

- **Python 3.10+** installed
- **pip** package manager
- **Windows, macOS, or Linux**

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd c:\Users\kaush\Downloads\AlibabaAutomation

# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Install chromium specifically (required for Alibaba search)
playwright install chromium
```

### Step 2: Verify Installation

```bash
# Check Python version
python --version  # Should be 3.10+

# Check FastAPI installation
python -c "import fastapi; print(fastapi.__version__)"

# Check Playwright installation
python -c "from playwright.async_api import async_playwright; print('Playwright OK')"

# Check CLIP installation
python -c "from transformers import CLIPModel; print('CLIP OK')"
```

---

## Running the Application

### Method 1: Direct Uvicorn (Recommended)

```bash
# Run development server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

### Method 2: Python Module

```bash
# Run as Python module
python -m uvicorn app.main:app --reload
```

### Method 3: Direct Script

```bash
# Run directly
python app/main.py
```

---

## API Usage

### Base URL
```
http://localhost:8000
```

### Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "Alibaba Image Search MVP is running"
}
```

### Upload Image & Search

**Endpoint:** `POST /api/search`

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@path/to/your/image.jpg"
```

**Using Python:**
```python
import requests

url = "http://localhost:8000/api/search"
files = {"file": open("image.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**Using Postman:**
1. Set method to `POST`
2. URL: `http://localhost:8000/api/search`
3. Go to "Body" tab → select "form-data"
4. Key: `file`, Type: File, Value: Select your image
5. Click "Send"

### Response Format

```json
{
  "status": "success",
  "message": "Found 25 product matches",
  "image_file": "image.jpg",
  "image_path": "uploads/20240203_120530_a1b2c3d4.jpg",
  "total_results": 25,
  "results": [
    {
      "id": "uuid-here",
      "rank": 1,
      "index": 1,
      "title": "High Quality LED Desk Lamp with USB Charging",
      "product_url": "https://www.alibaba.com/product/...",
      "image_url": "https://...",
      "price": "$5.50 - $8.20",
      "supplier": "Shenzhen Tech Electronics",
      "relevance_score": 0.89,
      "timestamp": "2024-02-03T12:05:30.123456"
    },
    {
      "id": "uuid-here",
      "rank": 2,
      "index": 2,
      "title": "Modern Minimalist Table Lamp with Touch Control",
      "product_url": "https://www.alibaba.com/product/...",
      "image_url": "https://...",
      "price": "$7.00 - $10.50",
      "supplier": "Guangzhou Lighting Co., Ltd.",
      "relevance_score": 0.85,
      "timestamp": "2024-02-03T12:05:30.123456"
    }
    // ... more results (up to 30)
  ],
  "timestamp": "2024-02-03T12:05:30.123456"
}
```

### Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- WebP (.webp)

**Maximum file size:** 50MB

---

## Auto-Generated Documentation

Once running, FastAPI provides interactive API documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

Visit these in your browser to explore and test endpoints interactively.

---

## How It Works (System Flow)

```
1. USER UPLOADS IMAGE
   └─> FastAPI receives multipart form-data
   └─> Image saved to uploads/ folder

2. IMAGE PREPROCESSING
   └─> Validate file type (JPEG, PNG, etc.)
   └─> Check file size (max 50MB)

3. CLIP EMBEDDING GENERATION
   └─> Load OpenAI CLIP model (first load takes ~5 seconds)
   └─> Extract image embedding (512-dimensional vector)
   └─> Normalize embedding

4. ALIBABA SEARCH (Playwright Automation)
   └─> Launch Chromium browser (headed mode)
   └─> Navigate to Alibaba.com
   └─> Attempt to upload image to search
   └─> Scroll and extract product listings
   └─> Parse HTML for: title, URL, image, price, supplier

5. RESULT RANKING
   └─> Calculate similarity between uploaded image embedding
       and product title embeddings
   └─> Sort by relevance score (0.0 - 1.0)
   └─> Filter out low-relevance results
   └─> Return top 20-30 results

6. JSON RESPONSE
   └─> User receives ranked product list with direct links
   └─> Each result includes supplier, price, and relevance score
```

---

## Configuration & Customization

### Modify CLIP Model

Edit [app/services/image_similarity.py](app/services/image_similarity.py#L26) to use different CLIP variants:

```python
# Option 1: Smaller/faster model
model = "openai/clip-vit-base-patch32"  # Current (recommended)

# Option 2: Larger/more accurate
model = "openai/clip-vit-large-patch14"

# Option 3: Alternative (from HuggingFace)
model = "facebook/clip-vit-base-patch32"
```

### Change Browser Mode

Edit [app/services/alibaba_search.py](app/services/alibaba_search.py#L58) to toggle debug mode:

```python
# Headed mode (see browser window - good for debugging)
browser = await p.chromium.launch(headless=False)

# Headless mode (no window - faster)
browser = await p.chromium.launch(headless=True)
```

### Adjust Result Limits

Edit [app/api/upload.py](app/api/upload.py#L43) to change max results:

```python
top_results = ranked_results[:30]  # Change 30 to desired limit
```

### Adjust Image Upload Folder

Edit [app/utils/image_utils.py](app/utils/image_utils.py#L10):

```python
UPLOAD_DIR = Path("uploads")  # Change to any directory
```

---

## Troubleshooting

### Issue: Playwright not found
```bash
# Solution: Install Playwright and browsers
pip install playwright
playwright install chromium
```

### Issue: CLIP model slow on first run
```
→ This is normal! The first run downloads the model (~1GB)
→ Subsequent runs use cached model and are fast
```

### Issue: Alibaba blocks searches
```
→ The system has fallback mock results
→ Mock results are returned if real search fails
→ Check browser window (headed mode) for what's happening
```

### Issue: "ModuleNotFoundError: No module named 'transformers'"
```bash
# Solution: Install missing dependency
pip install transformers torch torchvision
```

### Issue: Port 8000 already in use
```bash
# Use different port
uvicorn app.main:app --port 8001
```

### Issue: "No such file or directory: playwright"
```bash
# Solution: Run playwright install
python -m playwright install
```

---

## Performance Notes

| Operation | Time |
|-----------|------|
| CLIP model load (first time) | ~5-10 seconds |
| CLIP embedding generation | ~1-2 seconds |
| Playwright browser launch | ~2-3 seconds |
| Alibaba search & scraping | ~10-20 seconds |
| Result ranking | ~1-2 seconds |
| **Total (first run)** | ~20-40 seconds |
| **Subsequent runs** | ~15-25 seconds |

---

## Limitations (Phase-1 MVP)

- ❌ No user authentication (local only)
- ❌ No supplier messaging/contact system
- ❌ Limited to 30 results maximum
- ❌ Basic Alibaba scraping (may need updates if Alibaba changes UI)
- ❌ No database (results in memory only)
- ❌ No image caching
- ❌ Single-threaded (not optimized for concurrent requests)

---

## Future Enhancements (Phase-2+)

- [ ] Add user authentication and saved searches
- [ ] Implement database (PostgreSQL/MongoDB)
- [ ] Add supplier contact/messaging
- [ ] Cache CLIP model embeddings
- [ ] Support multiple product databases (Alibaba, Global Sources, etc.)
- [ ] Advanced filtering (by price, rating, country)
- [ ] Batch image processing
- [ ] REST API versioning
- [ ] Docker containerization
- [ ] Production hardening (rate limiting, input validation, etc.)

---

## Testing

### Quick Test Script

```bash
# Create test_api.py
python << 'EOF'
import requests
import json

# 1. Health check
resp = requests.get("http://localhost:8000/health")
print("Health Check:", resp.json())

# 2. Upload test image
with open("sample_image.jpg", "rb") as f:
    files = {"file": f}
    resp = requests.post("http://localhost:8000/api/search", files=files)
    result = resp.json()
    print(f"Status: {result['status']}")
    print(f"Results: {result['total_results']} products found")
    for product in result['results'][:3]:
        print(f"  - {product['title']} (score: {product['relevance_score']:.2f})")
EOF
```

---

## Code Examples

### Example 1: Using the API in Python

```python
import requests
from pathlib import Path

# Upload image and search
image_path = Path("my_product.jpg")
files = {"file": open(image_path, "rb")}

response = requests.post(
    "http://localhost:8000/api/search",
    files=files
)

data = response.json()

if data["status"] == "success":
    print(f"Found {data['total_results']} products:")
    for i, product in enumerate(data['results'][:5], 1):
        print(f"{i}. {product['title']}")
        print(f"   Supplier: {product['supplier']}")
        print(f"   Price: {product['price']}")
        print(f"   Relevance: {product['relevance_score']:.2%}")
        print(f"   Link: {product['product_url']}")
```

### Example 2: Batch Processing

```python
import requests
from pathlib import Path
import json

# Process multiple images
image_dir = Path("sample_images")

for image_file in image_dir.glob("*.jpg"):
    print(f"\nProcessing: {image_file.name}")
    
    with open(image_file, "rb") as f:
        files = {"file": f}
        response = requests.post("http://localhost:8000/api/search", files=files)
        result = response.json()
        
        # Save results
        output_file = image_file.stem + "_results.json"
        with open(output_file, "w") as out:
            json.dump(result, out, indent=2)
```

---

## File Structure Details

### [app/main.py](app/main.py)
- FastAPI application factory
- CORS configuration
- Route registration
- Health check endpoint

### [app/api/upload.py](app/api/upload.py)
- Image upload endpoint (`POST /api/search`)
- Orchestrates image → search → ranking pipeline
- Error handling and logging

### [app/services/image_similarity.py](app/services/image_similarity.py)
- CLIP model initialization and management
- Image embedding generation
- Text embedding generation
- Cosine similarity calculation

### [app/services/alibaba_search.py](app/services/alibaba_search.py)
- Playwright browser automation
- Alibaba search execution
- HTML parsing and scraping
- Product information extraction
- Fallback mock results

### [app/services/ranking.py](app/services/ranking.py)
- Result ranking by relevance
- Similarity scoring
- Duplicate removal
- Result filtering

### [app/utils/image_utils.py](app/utils/image_utils.py)
- File validation
- Image saving
- Image loading and resizing
- Dimension calculation

---

## Support & Contact

This is a working MVP. For production deployment, consider:
- Adding proper authentication
- Implementing rate limiting
- Using async workers (Celery)
- Adding database persistence
- Improving error handling
- Adding comprehensive logging

---

## License

This MVP is provided as-is for local development use.

---

## Version

**Version:** 1.0.0 (Phase-1 MVP)  
**Created:** February 2024  
**Status:** Working/Functional
