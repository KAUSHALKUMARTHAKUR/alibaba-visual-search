"""
Image similarity service using CLIP
Generates embeddings and calculates similarity scores
"""
import torch
import logging
from pathlib import Path
from PIL import Image
import numpy as np

try:
    from transformers import CLIPProcessor, CLIPModel
except ImportError:
    raise ImportError("Please install transformers: pip install transformers")

logger = logging.getLogger(__name__)


class ImageSimilarityService:
    """Service for image similarity using CLIP model"""
    
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32"):
        """
        Initialize CLIP model with lazy loading
        
        Args:
            model_name: HuggingFace model identifier
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model = None
        self._processor = None
        logger.info(f"Image Similarity Service initialized (lazy loading, device: {self.device})")
    
    def _load_model(self):
        """Lazy load the CLIP model when first needed"""
        if self._model is None:
            logger.info(f"Loading CLIP model: {self.model_name}")
            self._model = CLIPModel.from_pretrained(self.model_name).to(self.device)
            self._processor = CLIPProcessor.from_pretrained(self.model_name)
            self._model.eval()
            logger.info("CLIP model loaded successfully")
    
    @property
    def model(self):
        self._load_model()
        return self._model
    
    @property
    def processor(self):
        self._load_model()
        return self._processor
    
    def get_image_embedding(self, image_path: str) -> np.ndarray:
        """
        Generate embedding for a single image
        
        Args:
            image_path: Path to image file
        
        Returns:
            Numpy array of image embedding
        """
        try:
            # Load and preprocess image
            image = Image.open(image_path).convert("RGB")
            
            # Process image
            inputs = self.processor(images=image, return_tensors="pt").to(self.device)
            
            # Generate embedding
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
                # Handle case where output might be an object with different structure
                if hasattr(image_features, 'image_embeds'):
                    image_features = image_features.image_embeds
                elif hasattr(image_features, 'pooler_output'):
                    image_features = image_features.pooler_output
                elif hasattr(image_features, 'last_hidden_state'):
                    image_features = image_features.last_hidden_state[:, 0, :]
                # If it's already a tensor, use it directly
            
            # Normalize embedding - use torch.norm for tensor operations
            image_features = image_features / torch.norm(image_features, p=2, dim=-1, keepdim=True)
            
            # Convert to numpy
            embedding = image_features.cpu().numpy().flatten()
            
            logger.info(f"Generated embedding for: {image_path} (size: {embedding.shape[0]})")
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def get_text_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a text description
        
        Args:
            text: Text description
        
        Returns:
            Numpy array of text embedding
        """
        try:
            inputs = self.processor(text=[text], return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                text_features = self.model.get_text_features(**inputs)
                # Handle case where output might be an object with different structure
                if hasattr(text_features, 'text_embeds'):
                    text_features = text_features.text_embeds
                elif hasattr(text_features, 'pooler_output'):
                    text_features = text_features.pooler_output
                elif hasattr(text_features, 'last_hidden_state'):
                    text_features = text_features.last_hidden_state[:, 0, :]
                # If it's already a tensor, use it directly
            
            # Normalize embedding - use torch.norm for tensor operations
            text_features = text_features / torch.norm(text_features, p=2, dim=-1, keepdim=True)
            
            embedding = text_features.cpu().numpy().flatten()
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error generating text embedding: {str(e)}")
            raise
    
    @staticmethod
    def cosine_similarity(embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding (numpy array)
            embedding2: Second embedding (numpy array)
        
        Returns:
            Cosine similarity score between -1 and 1
        """
        # Normalize embeddings
        norm1 = embedding1 / (np.linalg.norm(embedding1) + 1e-8)
        norm2 = embedding2 / (np.linalg.norm(embedding2) + 1e-8)
        
        # Calculate cosine similarity
        similarity = np.dot(norm1, norm2)
        
        return float(similarity)
