"""
Ranking service
Ranks and sorts search results by similarity to uploaded image
"""
import logging
import numpy as np
from typing import List, Dict, Optional
from app.services.image_similarity import ImageSimilarityService
from app.utils.image_utils import load_image

logger = logging.getLogger(__name__)


class RankingService:
    """Service for ranking search results"""
    
    def __init__(self):
        """Initialize ranking service"""
        self.image_service = ImageSimilarityService()
        logger.info("Ranking Service initialized")
    
    def rank_results(
        self, 
        results: List[Dict], 
        query_embedding: np.ndarray,
        max_results: int = 30
    ) -> List[Dict]:
        """
        Rank search results by similarity to query image
        
        Args:
            results: List of product results from search
            query_embedding: CLIP embedding of query image
            max_results: Maximum results to return
        
        Returns:
            Sorted list of results with updated relevance scores
        """
        if not results:
            logger.warning("No results to rank")
            return []
        
        logger.info(f"Ranking {len(results)} results...")
        
        try:
            # Score each result
            scored_results = []
            
            for result in results:
                try:
                    # Get relevance score based on image URL if available
                    # For production, you'd download and analyze the actual images
                    relevance_score = self._calculate_relevance_score(result, query_embedding)
                    
                    result["relevance_score"] = relevance_score
                    scored_results.append(result)
                
                except Exception as e:
                    logger.warning(f"Error scoring result {result.get('title')}: {str(e)}")
                    continue
            
            # Sort by relevance score (descending)
            ranked_results = sorted(
                scored_results,
                key=lambda x: x.get("relevance_score", 0),
                reverse=True
            )
            
            # Limit to max results
            ranked_results = ranked_results[:max_results]
            
            # Add rank field
            for idx, result in enumerate(ranked_results, 1):
                result["rank"] = idx
            
            logger.info(f"Ranked and returning {len(ranked_results)} results")
            
            return ranked_results
        
        except Exception as e:
            logger.error(f"Error during ranking: {str(e)}")
            return results  # Return unranked results as fallback
    
    def _calculate_relevance_score(
        self, 
        result: Dict, 
        query_embedding: np.ndarray
    ) -> float:
        """
        Calculate relevance score for a single result
        
        Args:
            result: Product result dictionary
            query_embedding: CLIP embedding of query image
        
        Returns:
            Relevance score between 0 and 1
        """
        try:
            # Start with base score
            base_score = result.get("relevance_score", 0.5)
            
            # Try to enhance score based on product title
            title = result.get("title", "")
            if title:
                try:
                    title_embedding = self.image_service.get_text_embedding(title)
                    title_similarity = ImageSimilarityService.cosine_similarity(
                        query_embedding,
                        title_embedding
                    )
                    # Title similarity contributes 20% to final score
                    title_contribution = (title_similarity + 1) / 2 * 0.2
                    base_score = base_score * 0.8 + title_contribution
                except:
                    # If title embedding fails, just use base score
                    pass
            
            # Normalize to 0-1 range
            final_score = max(0, min(1, base_score))
            
            return final_score
        
        except Exception as e:
            logger.warning(f"Error calculating relevance score: {str(e)}")
            return result.get("relevance_score", 0.5)
    
    def filter_results(
        self,
        results: List[Dict],
        min_relevance: float = 0.3
    ) -> List[Dict]:
        """
        Filter results by minimum relevance threshold
        
        Args:
            results: List of ranked results
            min_relevance: Minimum relevance score to keep
        
        Returns:
            Filtered list of results
        """
        filtered = [
            r for r in results 
            if r.get("relevance_score", 0) >= min_relevance
        ]
        
        logger.info(f"Filtered {len(results)} results to {len(filtered)} above threshold {min_relevance}")
        
        return filtered
    
    def remove_duplicates(self, results: List[Dict]) -> List[Dict]:
        """
        Remove duplicate products from results
        
        Args:
            results: List of results
        
        Returns:
            List with duplicates removed
        """
        seen_urls = set()
        unique_results = []
        
        for result in results:
            url = result.get("product_url", "")
            if url and url not in seen_urls:
                unique_results.append(result)
                seen_urls.add(url)
        
        logger.info(f"Removed duplicates: {len(results)} -> {len(unique_results)} results")
        
        return unique_results
