from ...services.embedding_service import EmbeddingService
from ...repositories.posts import get_post

class EmbeddingWorker:
    """Background worker that generates embeddings for posts."""
    
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
    
    def process_post(self, post_id: str) -> dict:
        """Generate and persist embedding for a post.
        
        Returns dict with status and any error information.
        """
        post = get_post(post_id)
        if post is None:
            return {"status": "error", "error": "post not found"}
        
        # Skip if post already has embedding
        if post.embedding is not None:
            return {"status": "skipped", "reason": "embedding already exists"}
        
        # Generate embedding from post content
        try:
            embedding_result = self.embedding_service.embed(post.content or "")
            post.embedding = embedding_result["vector"]
            post.embedding_model = embedding_result["model"]
            post.embedding_dim = embedding_result["dimension"]
            
            return {"status": "success", "embedding_dim": embedding_result["dimension"]}
        except Exception as exc:
            return {"status": "error", "error": str(exc)}