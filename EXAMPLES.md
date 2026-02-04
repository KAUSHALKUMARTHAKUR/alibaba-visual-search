# 📚 USAGE EXAMPLES & API REFERENCE

## Table of Contents
1. [Installation Examples](#installation)
2. [Running the Server](#running-server)
3. [API Usage Examples](#api-examples)
4. [Integration Examples](#integration)
5. [Troubleshooting](#troubleshooting)

---

## Installation

### Windows (PowerShell)

```powershell
# 1. Navigate to project
cd c:\Users\kaush\Downloads\AlibabaAutomation

# 2. Create virtual environment (optional but recommended)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Playwright browsers
playwright install chromium

# 5. Verify installation
python -c "import fastapi, torch, transformers, playwright; print('All OK!')"
```

### Linux/macOS (Bash)

```bash
# 1. Navigate to project
cd ~/Downloads/AlibabaAutomation

# 2. Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Playwright browsers
playwright install chromium

# 5. Verify installation
python -c "import fastapi, torch, transformers, playwright; print('All OK!')"
```

---

## Running the Server

### Option 1: Using Batch Script (Windows)

```batch
# Double-click or run:
start.bat

# This will automatically:
# - Check Python version
# - Install dependencies
# - Install Playwright
# - Start the server on port 8000
```

### Option 2: Using Shell Script (Linux/macOS)

```bash
chmod +x start.sh
./start.sh
```

### Option 3: Manual Command

```bash
# Make sure you're in the project directory
cd AlibabaAutomation

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Option 4: With Custom Configuration

```bash
# Run on different port
uvicorn app.main:app --reload --port 8001

# Run in production mode (no auto-reload)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Run with custom settings
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload \
  --log-level info
```

---

## API Usage Examples

### 1. Health Check

**Endpoint:** `GET /health`

```bash
# cURL
curl http://localhost:8000/health

# Python
import requests
response = requests.get('http://localhost:8000/health')
print(response.json())

# Expected Response
{
  "status": "healthy",
  "message": "Alibaba Image Search MVP is running"
}
```

### 2. Image Upload & Search

**Endpoint:** `POST /api/search`

#### cURL Examples

```bash
# Basic usage
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@product.jpg"

# With pretty JSON output
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@product.jpg" | jq .

# Save response to file
curl -X POST "http://localhost:8000/api/search" \
  -H "accept: application/json" \
  -F "file=@product.jpg" > results.json
```

#### Python Examples

**Example 1: Simple Upload**

```python
import requests

# Upload image and get results
files = {'file': open('product.jpg', 'rb')}
response = requests.post('http://localhost:8000/api/search', files=files)

# Display results
result = response.json()
print(f"Status: {result['status']}")
print(f"Found {result['total_results']} products")

for product in result['results'][:5]:
    print(f"\n{product['rank']}. {product['title']}")
    print(f"   Price: {product['price']}")
    print(f"   Supplier: {product['supplier']}")
    print(f"   Relevance: {product['relevance_score']:.2%}")
```

**Example 2: With Error Handling**

```python
import requests
import json
from pathlib import Path

def search_alibaba(image_path):
    """Search Alibaba for products similar to image"""
    
    # Validate file exists
    if not Path(image_path).exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    try:
        # Upload image
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                'http://localhost:8000/api/search',
                files=files,
                timeout=300  # 5 minutes max
            )
        
        # Check response
        if response.status_code == 200:
            result = response.json()
            
            if result['status'] == 'success':
                return result['results']
            else:
                print(f"Search failed: {result.get('message')}")
                return []
        else:
            print(f"HTTP Error {response.status_code}: {response.text}")
            return []
    
    except requests.exceptions.Timeout:
        print("Request timed out (search took too long)")
        return []
    except requests.exceptions.ConnectionError:
        print("Cannot connect to server. Is it running?")
        return []
    except Exception as e:
        print(f"Error: {str(e)}")
        return []

# Usage
if __name__ == "__main__":
    results = search_alibaba('my_product.jpg')
    
    if results:
        print(f"Found {len(results)} products:")
        for product in results[:10]:
            print(f"  - {product['title'][:60]}")
    else:
        print("No results found")
```

**Example 3: Batch Processing**

```python
import requests
from pathlib import Path
import json
import time

def batch_search(image_folder):
    """Process multiple images"""
    
    image_folder = Path(image_folder)
    results_folder = Path("search_results")
    results_folder.mkdir(exist_ok=True)
    
    # Get all images
    images = list(image_folder.glob("*.jpg")) + \
             list(image_folder.glob("*.png"))
    
    print(f"Processing {len(images)} images...")
    
    for idx, image_path in enumerate(images, 1):
        print(f"\n[{idx}/{len(images)}] Processing: {image_path.name}")
        
        try:
            # Upload and search
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    'http://localhost:8000/api/search',
                    files=files,
                    timeout=300
                )
            
            if response.status_code == 200:
                result = response.json()
                
                # Save results
                output_file = results_folder / f"{image_path.stem}_results.json"
                with open(output_file, 'w') as f:
                    json.dump(result, f, indent=2)
                
                total = result.get('total_results', 0)
                print(f"✓ Found {total} products")
            else:
                print(f"✗ Error: HTTP {response.status_code}")
        
        except Exception as e:
            print(f"✗ Error: {str(e)}")
        
        # Be nice to the server
        if idx < len(images):
            time.sleep(2)
    
    print(f"\n✓ Results saved to {results_folder}")

# Usage
batch_search("product_images")
```

**Example 4: Save Product Data**

```python
import requests
import csv
from datetime import datetime

def save_results_to_csv(image_path, csv_filename=None):
    """Upload image and save results to CSV"""
    
    # Upload image
    with open(image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post('http://localhost:8000/api/search', files=files)
    
    if response.status_code != 200:
        print(f"Search failed: {response.status_code}")
        return
    
    result = response.json()
    
    # Generate filename if not provided
    if csv_filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"products_{timestamp}.csv"
    
    # Save to CSV
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'rank', 'title', 'supplier', 'price', 'relevance_score',
            'product_url', 'image_url'
        ])
        
        writer.writeheader()
        
        for product in result['results']:
            writer.writerow({
                'rank': product['rank'],
                'title': product['title'],
                'supplier': product['supplier'],
                'price': product['price'],
                'relevance_score': f"{product['relevance_score']:.2%}",
                'product_url': product['product_url'],
                'image_url': product['image_url']
            })
    
    print(f"✓ Results saved to {csv_filename}")

# Usage
save_results_to_csv('product.jpg', 'results.csv')
```

### 3. Postman Examples

#### Postman Collection (JSON)

```json
{
  "info": {
    "name": "Alibaba Image Search MVP",
    "version": "1.0.0"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "http://localhost:8000/health"
      }
    },
    {
      "name": "Upload Image & Search",
      "request": {
        "method": "POST",
        "url": "http://localhost:8000/api/search",
        "body": {
          "mode": "formdata",
          "formdata": [
            {
              "key": "file",
              "type": "file",
              "src": "product.jpg"
            }
          ]
        }
      }
    }
  ]
}
```

---

## Integration Examples

### 1. JavaScript/Node.js

```javascript
// Using fetch API
async function searchAlibaba(imageFile) {
    const formData = new FormData();
    formData.append('file', imageFile);
    
    try {
        const response = await fetch('http://localhost:8000/api/search', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            console.log(`Found ${result.total_results} products`);
            result.results.forEach((product, idx) => {
                console.log(`${idx + 1}. ${product.title}`);
                console.log(`   Price: ${product.price}`);
                console.log(`   Relevance: ${(product.relevance_score * 100).toFixed(2)}%`);
            });
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Usage
const fileInput = document.querySelector('input[type="file"]');
fileInput.addEventListener('change', (e) => {
    searchAlibaba(e.target.files[0]);
});
```

### 2. React Component

```jsx
import React, { useState } from 'react';

function ImageSearchForm() {
    const [file, setFile] = useState(null);
    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(false);
    
    const handleSearch = async (e) => {
        e.preventDefault();
        
        if (!file) {
            alert('Please select an image');
            return;
        }
        
        setLoading(true);
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const response = await fetch('http://localhost:8000/api/search', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                setResults(data.results);
            } else {
                alert('Search failed: ' + data.message);
            }
        } catch (error) {
            alert('Error: ' + error.message);
        } finally {
            setLoading(false);
        }
    };
    
    return (
        <div>
            <form onSubmit={handleSearch}>
                <input 
                    type="file" 
                    accept="image/*" 
                    onChange={(e) => setFile(e.target.files[0])}
                />
                <button type="submit" disabled={loading}>
                    {loading ? 'Searching...' : 'Search'}
                </button>
            </form>
            
            <div className="results">
                {results.map((product) => (
                    <div key={product.id} className="product-card">
                        <h3>{product.title}</h3>
                        <p>Supplier: {product.supplier}</p>
                        <p>Price: {product.price}</p>
                        <p>Match: {(product.relevance_score * 100).toFixed(1)}%</p>
                        <a href={product.product_url} target="_blank">
                            View on Alibaba
                        </a>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default ImageSearchForm;
```

### 3. Command Line Tool

```python
#!/usr/bin/env python3
"""CLI tool for Alibaba image search"""

import argparse
import requests
import json
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        description='Search Alibaba for products similar to an image'
    )
    parser.add_argument('image', help='Path to image file')
    parser.add_argument('-o', '--output', help='Output CSV file')
    parser.add_argument('-n', '--number', type=int, default=10, 
                        help='Number of results to display')
    parser.add_argument('--api-url', default='http://localhost:8000',
                        help='API base URL')
    
    args = parser.parse_args()
    
    # Validate image
    if not Path(args.image).exists():
        print(f"Error: Image not found: {args.image}", file=sys.stderr)
        sys.exit(1)
    
    # Upload and search
    print(f"Uploading {args.image}...", file=sys.stderr)
    
    with open(args.image, 'rb') as f:
        response = requests.post(
            f"{args.api_url}/api/search",
            files={'file': f}
        )
    
    if response.status_code != 200:
        print(f"Error: {response.status_code}", file=sys.stderr)
        sys.exit(1)
    
    result = response.json()
    
    # Display results
    print(f"\nFound {result['total_results']} products:\n")
    
    for product in result['results'][:args.number]:
        print(f"{product['rank']}. {product['title'][:70]}")
        print(f"   Supplier: {product['supplier']}")
        print(f"   Price: {product['price']}")
        print(f"   Match: {product['relevance_score']:.1%}")
        print(f"   URL: {product['product_url']}\n")
    
    # Save to CSV if requested
    if args.output:
        import csv
        with open(args.output, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'rank', 'title', 'supplier', 'price', 'relevance_score', 'product_url'
            ])
            writer.writeheader()
            for product in result['results']:
                writer.writerow({
                    'rank': product['rank'],
                    'title': product['title'],
                    'supplier': product['supplier'],
                    'price': product['price'],
                    'relevance_score': f"{product['relevance_score']:.2%}",
                    'product_url': product['product_url']
                })
        print(f"✓ Results saved to {args.output}")

if __name__ == '__main__':
    main()
```

Usage:
```bash
python cli_search.py product.jpg
python cli_search.py product.jpg -o results.csv -n 20
```

---

## Troubleshooting

### Server Won't Start

```bash
# Check if port 8000 is in use
netstat -an | grep 8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# Use different port
uvicorn app.main:app --port 8001
```

### CLIP Model Download Stuck

```
NORMAL! First download is ~1GB and takes 5-10 minutes.
It's cached after that.
```

### Browser Window Won't Open

Change in `app/config.py`:
```python
BROWSER_HEADLESS = True  # Set to False to see browser
```

### "Module not found" Errors

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check Python version
python --version  # Should be 3.10+
```

### Search Timeout

Increase timeout in your requests:
```python
response = requests.post(
    'http://localhost:8000/api/search',
    files=files,
    timeout=600  # 10 minutes
)
```

---

## Performance Tips

1. **First run?** Wait for CLIP to download (~1GB, 5-10 min)
2. **Multiple searches?** Reuse connections
3. **Batch processing?** Use threading for API calls (not images)
4. **Production?** Use process pool + caching

---

**Need more help?** See README.md for complete documentation.
