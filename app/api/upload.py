"""
Upload and search endpoint
Handles image upload and initiates Alibaba search
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import logging
from pathlib import Path
from datetime import datetime
import uuid

from app.services.image_similarity import ImageSimilarityService
from app.services.alibaba_search import AlibabaSearchService
from app.services.ranking import RankingService
from app.utils.image_utils import validate_image, save_uploaded_image

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
image_service = ImageSimilarityService()
search_service = AlibabaSearchService()
ranking_service = RankingService()


def _extract_search_term(filename: str, image_embedding, image_service) -> str:
    """
    Try to identify what the product is using CLIP text-image similarity
    
    Args:
        filename: Original filename
        image_embedding: CLIP embedding of the image
        image_service: ImageSimilarityService instance
    
    Returns:
        Best matching product category
    """
    # More specific product categories with detailed descriptions for better CLIP matching
    # Format: (description for CLIP, search_term to use)
    product_categories = [
        # Laptops & Computers
        ("a laptop computer notebook PC", "laptop"),
        ("a desktop computer tower PC", "desktop"),
        
        # Phones & Tablets
        ("a smartphone mobile phone cellphone", "smartphone"),
        ("a tablet iPad touchscreen device", "tablet"),
        
        # LED & Lighting - More specific categories
        ("a LED light bulb E27 B22 screw base white round bulb for home lighting", "LED bulb"),
        ("a LED strip light flexible RGB tape lights decoration", "LED strip"),
        ("a LED panel ceiling light flat square rectangular office lighting", "LED panel"),
        ("a LED floodlight outdoor spotlight security light", "LED floodlight"),
        ("a table lamp desk lamp bedside lamp", "table lamp"),
        ("a chandelier hanging pendant light fixture", "chandelier"),
        
        # Audio
        ("wireless bluetooth headphones over-ear headset", "headphones"),
        ("earbuds TWS in-ear wireless earphones", "earbuds"),
        ("bluetooth speaker portable audio", "speaker"),
        
        # Wearables
        ("a smartwatch wrist watch digital watch", "smartwatch"),
        ("a classic analog wristwatch timepiece", "watch"),
        
        # Camera & Photography
        ("a digital camera DSLR mirrorless camera", "camera"),
        ("a webcam USB camera for computer", "webcam"),
        ("a security camera CCTV surveillance camera", "security camera"),
        ("an action camera GoPro sports camera", "action camera"),
        
        # Computer Peripherals
        ("a mechanical keyboard computer keyboard", "keyboard"),
        ("a computer mouse gaming mouse", "mouse"),
        ("a computer monitor display screen", "monitor"),
        ("a printer inkjet laser printer", "printer"),
        
        # Cables & Chargers
        ("a USB cable charging cable data cable", "USB cable"),
        ("a phone charger power adapter", "charger"),
        ("a power bank portable battery charger", "power bank"),
        
        # Bags & Accessories
        ("a backpack laptop bag school bag", "backpack"),
        ("a handbag purse tote bag", "handbag"),
        ("a suitcase luggage travel bag", "luggage"),
        
        # Fashion
        ("shoes sneakers footwear", "shoes"),
        ("a t-shirt clothing apparel", "clothing"),
        ("sunglasses eyeglasses glasses", "glasses"),
        ("a wristwatch jewelry accessory", "jewelry"),
        
        # Home & Furniture
        ("an office chair ergonomic chair gaming chair", "chair"),
        ("a desk table furniture", "desk"),
        ("a sofa couch living room furniture", "sofa"),
        
        # Kitchen
        ("a kitchen appliance blender mixer", "kitchen appliance"),
        ("a coffee maker coffee machine", "coffee maker"),
        
        # Tools
        ("power tools drill screwdriver", "power tools"),
        ("hand tools wrench pliers", "hand tools"),
        
        # Toys & Games
        ("a toy children's toy game", "toy"),
        ("a drone quadcopter RC aircraft", "drone"),
        
        # Beauty
        ("beauty cosmetics makeup skincare", "beauty"),
        ("hair dryer styling tool", "hair dryer"),
    ]
    
    try:
        best_match = "product"
        best_score = -1
        all_scores = []
        
        for description, search_term in product_categories:
            text_embedding = image_service.get_text_embedding(description)
            similarity = ImageSimilarityService.cosine_similarity(image_embedding, text_embedding)
            all_scores.append((search_term, similarity))
            
            if similarity > best_score:
                best_score = similarity
                best_match = search_term
        
        # Sort and log top 5 matches
        all_scores.sort(key=lambda x: x[1], reverse=True)
        logger.info(f"Top 5 matches: {all_scores[:5]}")
        logger.info(f"Identified product as: {best_match} (score: {best_score:.3f})")
        return best_match
    except Exception as e:
        logger.warning(f"Could not identify product: {e}")
        # Try to extract from filename
        name = filename.lower().replace('_', ' ').replace('-', ' ')
        for word in ['laptop', 'phone', 'bulb', 'light', 'camera', 'watch', 'headphone']:
            if word in name:
                return word
        return "product"


@router.post("/search")
async def search_alibaba(file: UploadFile = File(...)):
    """
    Upload an image and search Alibaba for similar products
    
    Args:
        file: Image file (JPEG, PNG, etc.)
    
    Returns:
        JSON with 20-30 best-fit product results
    """
    try:
        # Validate uploaded file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not validate_image(file.content_type):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload an image (JPEG, PNG, etc.)"
            )
        
        logger.info(f"Processing image upload: {file.filename}")
        
        # Save the uploaded image
        image_path = await save_uploaded_image(file)
        logger.info(f"Image saved to: {image_path}")
        
        # Extract image embedding using CLIP
        logger.info("Extracting image embedding...")
        image_embedding = image_service.get_image_embedding(image_path)
        
        # Perform Alibaba search using Playwright
        logger.info("Starting Alibaba search...")
        search_results = search_service.search_on_alibaba(image_path)
        
        if not search_results:
            logger.warning("No results found from Alibaba search, returning fallback results")
            # Try to identify the product from filename or use generic term
            search_term = _extract_search_term(file.filename, image_embedding, image_service)
            search_results = search_service.get_fallback_results(search_term)
        
        # Rank results by similarity using image embedding
        logger.info(f"Ranking {len(search_results)} results...")
        ranked_results = ranking_service.rank_results(
            search_results, 
            image_embedding
        )
        
        # Limit to top 30 results
        top_results = ranked_results[:30]
        
        logger.info(f"Returning {len(top_results)} results to user")
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": f"Found {len(top_results)} product matches",
                "image_file": file.filename,
                "image_path": str(image_path),
                "total_results": len(top_results),
                "results": top_results,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during search: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )
