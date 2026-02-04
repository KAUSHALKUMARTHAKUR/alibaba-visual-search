"""
Sample test script to verify the MVP is working
Run this after starting the FastAPI server
"""
import requests
import json
import time
from pathlib import Path
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"
HEALTH_ENDPOINT = f"{API_URL}/health"
SEARCH_ENDPOINT = f"{API_URL}/api/search"


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def test_health_check():
    """Test the health check endpoint"""
    print_section("1. HEALTH CHECK TEST")
    
    try:
        response = requests.get(HEALTH_ENDPOINT, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Status: {response.status_code}")
            print(f"✓ Response: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"✗ Unexpected status code: {response.status_code}")
            return False
    
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to {API_URL}")
        print(f"  Make sure the server is running: uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_image_upload():
    """Test image upload and search functionality"""
    print_section("2. IMAGE UPLOAD & SEARCH TEST")
    
    # Create a sample image for testing
    test_image_path = Path("test_sample.jpg")
    
    # Check if test image exists, if not provide instructions
    if not test_image_path.exists():
        print(f"⚠ Test image not found: {test_image_path}")
        print("✓ To test the upload endpoint, provide a test image:")
        print(f"  - Place an image at: {test_image_path.absolute()}")
        print("  - Or modify this script to use your own image")
        return None
    
    try:
        print(f"Uploading image: {test_image_path}")
        
        with open(test_image_path, "rb") as f:
            files = {"file": f}
            start_time = time.time()
            
            response = requests.post(SEARCH_ENDPOINT, files=files, timeout=300)
            
            elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✓ Status: {response.status_code}")
            print(f"✓ Time taken: {elapsed_time:.2f} seconds")
            print(f"✓ Status message: {data.get('message')}")
            print(f"✓ Total results: {data.get('total_results')}")
            
            # Display top 3 results
            results = data.get('results', [])
            if results:
                print(f"\n  Top 3 Results:")
                for idx, product in enumerate(results[:3], 1):
                    print(f"\n  {idx}. {product['title'][:60]}")
                    print(f"     Rank: {product.get('rank')}")
                    print(f"     Supplier: {product.get('supplier')}")
                    print(f"     Price: {product.get('price')}")
                    print(f"     Relevance: {product.get('relevance_score'):.2%}")
                    print(f"     Product URL: {product.get('product_url')[:50]}...")
            
            return True
        else:
            print(f"✗ Unexpected status code: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    
    except FileNotFoundError:
        print(f"✗ Test image file not found: {test_image_path}")
        return None
    except requests.exceptions.Timeout:
        print(f"✗ Request timeout (search took longer than 5 minutes)")
        return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_api_documentation():
    """Test that API documentation is available"""
    print_section("3. API DOCUMENTATION TEST")
    
    try:
        swagger_url = f"{API_URL}/docs"
        redoc_url = f"{API_URL}/redoc"
        
        response_swagger = requests.get(swagger_url, timeout=5)
        response_redoc = requests.get(redoc_url, timeout=5)
        
        if response_swagger.status_code == 200:
            print(f"✓ Swagger UI available: {swagger_url}")
        else:
            print(f"✗ Swagger UI not available")
        
        if response_redoc.status_code == 200:
            print(f"✓ ReDoc available: {redoc_url}")
        else:
            print(f"✗ ReDoc not available")
        
        return response_swagger.status_code == 200 and response_redoc.status_code == 200
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def main():
    """Run all tests"""
    print(f"\n{'*'*60}")
    print(f"  Alibaba Image Search MVP - Test Suite")
    print(f"  API URL: {API_URL}")
    print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'*'*60}")
    
    results = {}
    
    # Test 1: Health check
    results['health_check'] = test_health_check()
    
    if results['health_check']:
        # Test 2: API documentation
        results['api_docs'] = test_api_documentation()
        
        # Test 3: Image upload (optional if test image not available)
        results['image_upload'] = test_image_upload()
    
    # Summary
    print_section("TEST SUMMARY")
    print(f"✓ Health Check: {'PASS' if results['health_check'] else 'FAIL'}")
    print(f"✓ API Documentation: {'PASS' if results.get('api_docs') else 'FAIL'}")
    
    if results.get('image_upload') is not None:
        print(f"✓ Image Upload: {'PASS' if results['image_upload'] else 'FAIL'}")
    else:
        print(f"⚠ Image Upload: SKIPPED (test image not available)")
    
    print_section("NEXT STEPS")
    print("""
1. Access API Documentation:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

2. Test with your own image:
   curl -X POST "http://localhost:8000/api/search" \\
     -H "accept: application/json" \\
     -F "file=@your_image.jpg"

3. Check the uploads/ folder for saved images

4. Monitor the terminal for detailed logging output
    """)
    
    print(f"\n{'*'*60}\n")


if __name__ == "__main__":
    main()
