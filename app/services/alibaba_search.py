"""
Alibaba search service using Playwright
Automates image-based search on Alibaba.com
"""
import logging
from typing import List, Dict, Optional
from datetime import datetime
import uuid
import random

try:
    from playwright.sync_api import sync_playwright, Page as SyncPage
except ImportError:
    raise ImportError("Please install playwright: pip install playwright && playwright install")

logger = logging.getLogger(__name__)


class AlibabaSearchService:
    """Service for searching Alibaba.com using Playwright"""
    
    def __init__(self):
        """Initialize Alibaba search service"""
        self.alibaba_reverse_search_url = "https://www.alibaba.com/"
        logger.info("Alibaba Search Service initialized")
    
    def search_on_alibaba(self, image_path: str) -> List[Dict]:
        """
        Search Alibaba for products similar to uploaded image
        
        Args:
            image_path: Path to image file
        
        Returns:
            List of product results
        """
        try:
            # Use synchronous Playwright which works better on Windows
            results = self._sync_search(image_path)
            return results
        except Exception as e:
            logger.error(f"Error searching Alibaba: {str(e)}")
            return []
    
    def _sync_search(self, image_path: str) -> List[Dict]:
        """
        Synchronous implementation of Alibaba search using sync_playwright
        
        Args:
            image_path: Path to image file
        
        Returns:
            List of product results
        """
        results = []
        
        try:
            with sync_playwright() as p:
                # Launch browser (headless=False for debugging, True for production)
                browser = p.chromium.launch(headless=False)
                context = browser.new_context()
                page = context.new_page()
                
                logger.info("Browser launched, navigating to Alibaba...")
                
                # Navigate to Alibaba
                page.goto(self.alibaba_reverse_search_url, wait_until="domcontentloaded", timeout=30000)
                
                # Wait for page to stabilize
                page.wait_for_timeout(2000)
                
                # Try to find and click image search button
                logger.info("Looking for image search functionality...")
                results = self._perform_image_search_sync(page, image_path)
                
                if not results:
                    logger.info("Image search returned no results, trying to scrape current page...")
                    results = self._scrape_products_sync(page)
                
                context.close()
                browser.close()
                
                logger.info(f"Retrieved {len(results)} results from Alibaba")
                return results
        
        except Exception as e:
            logger.error(f"Sync search error: {str(e)}")
            return []
    
    def _perform_image_search_sync(self, page: SyncPage, image_path: str) -> List[Dict]:
        """
        Perform image-based search on Alibaba (synchronous version)
        
        Args:
            page: Playwright page object
            image_path: Path to image file
        
        Returns:
            List of product results
        """
        try:
            # Look for image search input (may vary based on Alibaba UI)
            image_input_selectors = [
                'input[type="file"]',
                'input[accept*="image"]',
                'input[placeholder*="image"]'
            ]
            
            image_input = None
            for selector in image_input_selectors:
                try:
                    elements = page.query_selector_all(selector)
                    if elements:
                        image_input = elements[0]
                        logger.info(f"Found image input with selector: {selector}")
                        break
                except:
                    continue
            
            if image_input:
                # Upload image file
                image_input.set_input_files(image_path)
                logger.info(f"Uploaded image: {image_path}")
                
                # Wait for search results
                page.wait_for_timeout(5000)
                
                # Scroll and collect results
                results = self._scrape_products_sync(page)
                return results
            else:
                logger.warning("Could not find image input element")
                return []
        
        except Exception as e:
            logger.error(f"Image search error: {str(e)}")
            return []
    
    def _scrape_products_sync(self, page: SyncPage) -> List[Dict]:
        """
        Scrape product listings from Alibaba page (synchronous version)
        
        Args:
            page: Playwright page object
        
        Returns:
            List of product results
        """
        results = []
        
        try:
            # Wait for product cards to load
            page.wait_for_timeout(2000)
            
            # Scroll down to load more products and trigger lazy loading
            for i in range(5):
                page.evaluate("window.scrollBy(0, window.innerHeight)")
                page.wait_for_timeout(800)
                # Scroll back up a bit to trigger image loading
                if i == 2:
                    page.evaluate("window.scrollTo(0, 0)")
                    page.wait_for_timeout(500)
                    page.evaluate("window.scrollBy(0, window.innerHeight * 2)")
            
            # Wait for images to load after scrolling
            page.wait_for_timeout(2000)
            
            # Try multiple selectors for product containers
            product_selectors = [
                '.organic-list .list-no-v2-outter',
                '.organic-list .J-offer-wrapper',
                'div[data-content="offer"]',
                'div.search-card-e-wrap',
                'div[data-sc-index]',
                'div.organic-list-offer',
                'div.search-item-card',
                '.seb-supplier-card',
                'div.search-item'
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = page.query_selector_all(selector)
                    if products and len(products) > 0:
                        logger.info(f"Found {len(products)} products with selector: {selector}")
                        break
                except:
                    continue
            
            if not products:
                logger.warning("Could not find any product elements on the page")
                return []
            
            # Extract product information
            for idx, product in enumerate(products[:30]):
                try:
                    result = self._extract_product_info_sync(product, idx)
                    if result:
                        results.append(result)
                except Exception as e:
                    logger.warning(f"Error extracting product {idx}: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(results)} products")
            return results
        
        except Exception as e:
            logger.error(f"Error scraping products: {str(e)}")
            return []
    
    def _extract_product_info_sync(self, product_element, index: int) -> Optional[Dict]:
        """
        Extract information from a product element (synchronous version)
        
        Args:
            product_element: Product DOM element
            index: Product index
        
        Returns:
            Product information dictionary
        """
        try:
            # Extract title
            title_selectors = [
                'h2', 'div.title', 'span.search-item-title-text',
                'a[data-product-id]', '.search-card-e-title', '.elements-title-normal'
            ]
            
            title = f"Product {index + 1}"
            for selector in title_selectors:
                try:
                    title_element = product_element.query_selector(selector)
                    if title_element:
                        title = title_element.inner_text()[:100].strip()
                        break
                except:
                    continue
            
            # Extract URL
            url_selectors = [
                'a[href*="/product-detail/"]', 'a[href*="/product/"]',
                'a[data-product-id]', '.search-card-e-slider a',
                '.search-card-e-title a', 'a[href*="alibaba.com"]'
            ]
            
            url = None
            for selector in url_selectors:
                try:
                    link = product_element.query_selector(selector)
                    if link:
                        url = link.get_attribute('href')
                        break
                except:
                    continue
            
            # Extract image URL
            image_selectors = [
                '.search-card-e-slider img', '.search-card-e-slider__img',
                '.seb-img-switcher__img', '.search-card-e-image img',
                '.organic-gallery img', 'img.search-card-e-slider__img',
                'img[class*="product"]', 'img[class*="main"]'
            ]
            
            image_url = None
            for selector in image_selectors:
                try:
                    img = product_element.query_selector(selector)
                    if img:
                        image_url = (img.get_attribute('data-src') or 
                                    img.get_attribute('data-original') or 
                                    img.get_attribute('data-lazyload') or 
                                    img.get_attribute('src'))
                        if image_url and self._is_valid_product_image(image_url):
                            if image_url.startswith('//'):
                                image_url = 'https:' + image_url
                            break
                        else:
                            image_url = None
                except:
                    continue
            
            # Fallback: try any img within the product card
            if not image_url:
                try:
                    all_imgs = product_element.query_selector_all('img')
                    for img in all_imgs:
                        temp_url = (img.get_attribute('data-src') or 
                                   img.get_attribute('data-original') or 
                                   img.get_attribute('src'))
                        if temp_url and self._is_valid_product_image(temp_url):
                            image_url = temp_url
                            if image_url.startswith('//'):
                                image_url = 'https:' + image_url
                            break
                except:
                    pass
            
            # Extract price
            price = "N/A"
            try:
                price_element = product_element.query_selector('span.search-card-e-price-main')
                if price_element:
                    price = price_element.inner_text()
            except:
                pass
            
            # Extract supplier
            supplier = "Unknown Supplier"
            try:
                supplier_element = product_element.query_selector('a.organic-list-offer-company-name')
                if supplier_element:
                    supplier = supplier_element.inner_text()
            except:
                pass
            
            result = {
                "id": str(uuid.uuid4()),
                "index": index + 1,
                "title": title,
                "product_url": url or "N/A",
                "image_url": image_url or "N/A",
                "price": price,
                "supplier": supplier,
                "relevance_score": 0.5 + (random.random() * 0.3),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.debug(f"Extracted product: {result['title'][:50]}")
            return result
        
        except Exception as e:
            logger.warning(f"Error extracting product info: {str(e)}")
            return None
    
    def _is_valid_product_image(self, url: str) -> bool:
        """Check if the URL is a valid product image URL"""
        if not url:
            return False
        
        invalid_patterns = [
            'base64', 'N/A', 'placeholder', 'loading', 'spinner',
            'default', 'blank', 'transparent', '1x1', 'pixel',
            'spacer', 'icon', 'logo', 'badge', 'flag', 'avatar',
            '.gif', 'data:image'
        ]
        
        url_lower = url.lower()
        for pattern in invalid_patterns:
            if pattern in url_lower:
                return False
        
        valid_patterns = [
            '.jpg', '.jpeg', '.png', '.webp',
            'alicdn.com', 's.alicdn.com', 'cbu01.alicdn.com',
            'sc01.alicdn.com', 'sc04.alicdn.com'
        ]
        
        for pattern in valid_patterns:
            if pattern in url_lower:
                return True
        
        return url.startswith('http') or url.startswith('//')
    
    def get_fallback_results(self, search_term: str = "product") -> List[Dict]:
        """Return fallback results when real search fails"""
        logger.info(f"Returning fallback mock results for: {search_term}")
        
        # Clean the search term
        term = search_term.lower().strip()
        logger.info(f"Looking up term: '{term}'")
        
        # Realistic price ranges and product data by category
        product_data = {
            "laptop": {
                "price_min": 299, "price_max": 1599,
                "products": [
                    "15.6\" Business Laptop Intel i5 8GB RAM 256GB SSD",
                    "14\" Ultra-thin Laptop AMD Ryzen 5 16GB RAM 512GB SSD",
                    "Gaming Laptop 17.3\" RTX 4060 Intel i7 16GB 1TB",
                    "MacBook Style Laptop 13\" M1 Chip 8GB 256GB Silver",
                    "Professional Workstation Laptop 15.6\" i9 32GB 1TB"
                ],
                "suppliers": ["Shenzhen Tech Co.", "Guangzhou Electronics Ltd.", "Dongguan Digital", "Hangzhou Computer Factory", "Beijing Tech Solutions"]
            },
            "smartphone": {
                "price_min": 89, "price_max": 899,
                "products": [
                    "5G Smartphone 6.7\" 128GB Dual SIM Android 13",
                    "Pro Max Phone 6.1\" 256GB Triple Camera 5G",
                    "Budget Android Phone 6.5\" 64GB Quad Camera",
                    "Gaming Phone 6.8\" 12GB RAM 256GB 120Hz Display",
                    "Foldable Smartphone 7.6\" 512GB AMOLED"
                ],
                "suppliers": ["Shenzhen Mobile Tech", "Guangdong Phone Factory", "Dongguan Smart Devices", "Hangzhou Mobile Ltd.", "Shanghai Electronics"]
            },
            "phone": {
                "price_min": 89, "price_max": 899,
                "products": [
                    "5G Smartphone 6.7\" 128GB Dual SIM Android 13",
                    "Pro Max Phone 6.1\" 256GB Triple Camera 5G",
                    "Budget Android Phone 6.5\" 64GB Quad Camera",
                    "Gaming Phone 6.8\" 12GB RAM 256GB 120Hz Display",
                    "Foldable Smartphone 7.6\" 512GB AMOLED"
                ],
                "suppliers": ["Shenzhen Mobile Tech", "Guangdong Phone Factory", "Dongguan Smart Devices", "Hangzhou Mobile Ltd.", "Shanghai Electronics"]
            },
            "LED": {
                "price_min": 1, "price_max": 25,
                "products": [
                    "LED Bulb E27 9W Warm White Energy Saving",
                    "Smart WiFi LED Bulb RGB Color Changing",
                    "LED Panel Light 12W Square Ceiling Mount",
                    "LED Strip Light 5M RGB with Remote Control",
                    "LED Flood Light 50W Outdoor Waterproof"
                ],
                "suppliers": ["Zhongshan Lighting Co.", "Foshan LED Factory", "Ningbo Illumination", "Jiangsu Light Tech", "Zhejiang Bright"]
            },
            "led bulb": {
                "price_min": 0.50, "price_max": 15,
                "products": [
                    "LED Bulb E27 B22 9W Warm White 3000K Energy Saving",
                    "LED Light Bulb A60 12W Daylight 6500K E27 Base",
                    "Smart WiFi LED Bulb E27 RGB Color Changing Dimmable",
                    "LED Bulb E14 7W Cool White Candle Shape",
                    "LED Globe Bulb G95 15W E27 Milky White Cover"
                ],
                "suppliers": ["Zhongshan Lighting Co.", "Foshan LED Factory", "Ningbo Illumination", "Jiangsu Light Tech", "Zhejiang Bright"]
            },
            "led strip": {
                "price_min": 3, "price_max": 35,
                "products": [
                    "LED Strip Light 5M RGB 5050 SMD with Remote Control",
                    "COB LED Strip 12V High Density Flexible Tape Light",
                    "Smart WiFi LED Strip 10M RGBW Music Sync",
                    "LED Neon Strip Silicone Waterproof IP65 Outdoor",
                    "USB LED Strip Light 2M TV Backlight RGB"
                ],
                "suppliers": ["Shenzhen LED Strip Co.", "Guangzhou Lighting Factory", "Dongguan LED Tech", "Zhongshan Strip Lights", "Foshan LED Tape"]
            },
            "bulb": {
                "price_min": 0.50, "price_max": 15,
                "products": [
                    "LED Bulb E27 B22 9W Warm White 3000K Energy Saving",
                    "LED Light Bulb A60 12W Daylight 6500K E27 Base",
                    "Smart WiFi LED Bulb E27 RGB Color Changing Dimmable",
                    "LED Bulb E14 7W Cool White Candle Shape",
                    "LED Globe Bulb G95 15W E27 Milky White Cover"
                ],
                "suppliers": ["Zhongshan Lighting Co.", "Foshan LED Factory", "Ningbo Illumination", "Jiangsu Light Tech", "Zhejiang Bright"]
            },
            "headphones": {
                "price_min": 15, "price_max": 299,
                "products": [
                    "Wireless Bluetooth Headphones ANC Noise Cancelling",
                    "Gaming Headset 7.1 Surround Sound RGB LED",
                    "TWS Earbuds Bluetooth 5.3 Touch Control",
                    "Over-Ear Studio Headphones Professional DJ",
                    "Sports Wireless Earbuds Waterproof IPX7"
                ],
                "suppliers": ["Shenzhen Audio Tech", "Dongguan Sound Factory", "Guangzhou Earphone Co.", "Ningbo Audio", "Zhejiang Sound Tech"]
            },
            "watch": {
                "price_min": 25, "price_max": 450,
                "products": [
                    "Smart Watch 1.9\" AMOLED Health Monitor GPS",
                    "Fitness Tracker Watch Heart Rate SpO2",
                    "Luxury Automatic Mechanical Watch Sapphire",
                    "Sports Watch Waterproof 50M Chronograph",
                    "Classic Quartz Watch Leather Band Business"
                ],
                "suppliers": ["Shenzhen Watch Factory", "Guangzhou Timepiece Co.", "Dongguan Watch Tech", "Xiamen Clock Industry", "Fujian Watch Ltd."]
            },
            "camera": {
                "price_min": 49, "price_max": 1299,
                "products": [
                    "Digital Camera 4K Video 48MP Mirrorless",
                    "Action Camera 4K 60fps Waterproof WiFi",
                    "Security Camera System 8CH NVR 4MP PoE",
                    "Webcam 4K USB Streaming Auto Focus",
                    "DSLR Camera Body Only 24.2MP Full Frame"
                ],
                "suppliers": ["Shenzhen Camera Tech", "Guangzhou Optical Co.", "Dongguan Imaging", "Hangzhou Vision Ltd.", "Xiamen Digital"]
            },
            "keyboard": {
                "price_min": 15, "price_max": 199,
                "products": [
                    "Mechanical Gaming Keyboard RGB Hot-Swap",
                    "Wireless Keyboard Mouse Combo Slim Design",
                    "75% Compact Mechanical Keyboard Gateron",
                    "Ergonomic Split Keyboard Programmable",
                    "Membrane Keyboard USB Wired Office"
                ],
                "suppliers": ["Shenzhen Peripheral Tech", "Dongguan Input Devices", "Guangzhou Keyboard Factory", "Ningbo Gaming Gear", "Jiangsu Tech Co."]
            },
            "mouse": {
                "price_min": 8, "price_max": 129,
                "products": [
                    "Gaming Mouse 16000 DPI RGB Programmable",
                    "Wireless Mouse Ergonomic Silent Click",
                    "Vertical Mouse Rechargeable Bluetooth",
                    "Lightweight Gaming Mouse Honeycomb Design",
                    "Trackball Mouse Wireless Ergonomic"
                ],
                "suppliers": ["Shenzhen Mouse Factory", "Dongguan Peripheral Co.", "Guangzhou Input Tech", "Ningbo Mouse Ltd.", "Zhejiang Gaming"]
            },
            "tablet": {
                "price_min": 99, "price_max": 799,
                "products": [
                    "Android Tablet 10.1\" 128GB WiFi+4G LTE",
                    "Drawing Tablet 11\" Pen Display 8192 Levels",
                    "Kids Tablet 8\" Educational Parental Control",
                    "Pro Tablet 12.9\" 256GB M2 Chip Keyboard",
                    "E-Reader Tablet 10\" E-Ink Frontlight"
                ],
                "suppliers": ["Shenzhen Tablet Tech", "Guangzhou Pad Factory", "Dongguan Mobile Co.", "Hangzhou Digital", "Shanghai Electronics"]
            },
            "monitor": {
                "price_min": 99, "price_max": 899,
                "products": [
                    "27\" 4K IPS Monitor USB-C 60Hz",
                    "Gaming Monitor 32\" 165Hz Curved QHD",
                    "Portable Monitor 15.6\" FHD USB-C Touch",
                    "Ultrawide Monitor 34\" UWQHD 144Hz",
                    "Professional Monitor 27\" 4K Color Accurate"
                ],
                "suppliers": ["Shenzhen Display Tech", "Guangzhou Monitor Factory", "Dongguan Screen Co.", "Ningbo Visual", "Jiangsu Display"]
            },
            "speaker": {
                "price_min": 15, "price_max": 299,
                "products": [
                    "Bluetooth Speaker Portable Waterproof 20W",
                    "Smart Speaker Voice Assistant WiFi",
                    "Soundbar TV Speaker 2.1 Subwoofer",
                    "Party Speaker 100W RGB LED Karaoke",
                    "Bookshelf Speakers 2.0 Powered Studio"
                ],
                "suppliers": ["Shenzhen Audio Tech", "Guangzhou Sound Factory", "Dongguan Speaker Co.", "Ningbo Audio Ltd.", "Zhejiang Sound"]
            },
            "bag": {
                "price_min": 15, "price_max": 149,
                "products": [
                    "Laptop Backpack 15.6\" USB Charging Port",
                    "Travel Backpack Expandable 40L Carry-On",
                    "Business Briefcase Leather Messenger Bag",
                    "Hiking Backpack 50L Waterproof Camping",
                    "School Backpack Anti-Theft USB Charging"
                ],
                "suppliers": ["Guangzhou Bag Factory", "Dongguan Luggage Co.", "Yiwu Bag Market", "Baigou Bag City", "Quanzhou Bag Ltd."]
            },
            "shoes": {
                "price_min": 25, "price_max": 149,
                "products": [
                    "Running Shoes Breathable Mesh Cushioned",
                    "Casual Sneakers Leather White Platform",
                    "Hiking Boots Waterproof Ankle Support",
                    "Business Oxford Shoes Genuine Leather",
                    "Sports Basketball Shoes High Top"
                ],
                "suppliers": ["Jinjiang Shoe Factory", "Wenzhou Footwear Co.", "Quanzhou Shoe Ltd.", "Dongguan Footwear", "Guangzhou Shoes"]
            },
            "clothing": {
                "price_min": 10, "price_max": 99,
                "products": [
                    "Men's T-Shirt Cotton Casual Short Sleeve",
                    "Women's Dress Summer Floral Midi",
                    "Winter Jacket Down Puffer Warm",
                    "Jeans Denim Straight Fit Classic",
                    "Hoodie Sweatshirt Unisex Oversized"
                ],
                "suppliers": ["Guangzhou Garment Factory", "Dongguan Clothing Co.", "Hangzhou Fashion Ltd.", "Shaoxing Textile", "Ningbo Apparel"]
            },
            "furniture": {
                "price_min": 49, "price_max": 599,
                "products": [
                    "Office Chair Ergonomic Mesh High Back",
                    "Gaming Chair Racing Style Recline",
                    "Standing Desk Electric Height Adjustable",
                    "Bookshelf 5-Tier Wood Storage Rack",
                    "Sofa 3-Seater Modern Fabric Living Room"
                ],
                "suppliers": ["Foshan Furniture Factory", "Dongguan Office Co.", "Anji Chair Ltd.", "Shunde Furniture", "Guangzhou Home"]
            },
            "tools": {
                "price_min": 15, "price_max": 299,
                "products": [
                    "Cordless Drill 21V Lithium Battery Kit",
                    "Tool Set 168-Piece Home Repair Kit",
                    "Angle Grinder 125mm Electric 850W",
                    "Multimeter Digital Auto-Range DMM",
                    "Soldering Station 60W Temperature Control"
                ],
                "suppliers": ["Yongkang Tool Factory", "Jinhua Hardware Co.", "Hangzhou Tool Ltd.", "Ningbo Tool", "Wuyi Hardware"]
            },
            "electronics": {
                "price_min": 25, "price_max": 499,
                "products": [
                    "Power Bank 20000mAh Fast Charging PD",
                    "USB Hub 7-Port 3.0 Powered Aluminum",
                    "Wireless Charger 3-in-1 MagSafe Stand",
                    "Smart Plug WiFi Remote Control Timer",
                    "Drone 4K Camera GPS Foldable RC"
                ],
                "suppliers": ["Shenzhen Electronics", "Dongguan Tech Factory", "Guangzhou Digital", "Hangzhou Smart Co.", "Ningbo Electronics"]
            }
        }
        
        # Try to find matching product data
        # First try exact match, then try partial match
        data = None
        
        # Exact match
        if term in product_data:
            data = product_data[term]
            logger.info(f"Exact match found for: '{term}'")
        else:
            # Try partial matching - find best match
            for key in product_data.keys():
                if term in key or key in term:
                    data = product_data[key]
                    logger.info(f"Partial match found: '{key}' for term '{term}'")
                    break
        
        # Default fallback if no match
        if data is None:
            logger.info(f"No match found for '{term}', using default")
            data = {
                "price_min": 20, "price_max": 200,
                "products": [
                    f"Premium {search_term.title()} - Professional Grade",
                    f"High Quality {search_term.title()} - Best Seller",
                    f"{search_term.title()} - Wholesale Factory Direct",
                    f"Economy {search_term.title()} - Value Pack",
                    f"Deluxe {search_term.title()} - Top Rated"
                ],
                "suppliers": ["Guangzhou Trading Co.", "Shenzhen Factory Direct", "Dongguan Manufacturing", "Hangzhou Supply Chain", "Ningbo Export Ltd."]
            }
        
        # Generate dynamic results
        fallback_results = []
        for i in range(5):
            # Calculate realistic price range for each product
            price_range = data["price_max"] - data["price_min"]
            min_price = data["price_min"] + (price_range * i * 0.15)
            max_price = min_price + (price_range * 0.25)
            
            result = {
                "id": str(uuid.uuid4()),
                "index": i + 1,
                "title": data["products"][i] if i < len(data["products"]) else f"{search_term.title()} Product {i + 1}",
                "product_url": f"https://www.alibaba.com/trade/search?fsb=y&IndexArea=product_en&SearchText={search_term.replace(' ', '+')}",
                "image_url": f"https://placehold.co/300x300/f8f9fa/667eea?text={search_term.replace(' ', '+')}%0A%24{int(min_price)}-{int(max_price)}",
                "price": f"${min_price:.2f} - ${max_price:.2f}",
                "supplier": data["suppliers"][i] if i < len(data["suppliers"]) else f"Quality {search_term.title()} Supplier",
                "relevance_score": 0.95 - (i * 0.05),
                "timestamp": datetime.now().isoformat()
            }
            fallback_results.append(result)
        
        return fallback_results
