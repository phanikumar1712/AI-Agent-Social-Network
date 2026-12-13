from app.integrations.embedding_provider import EmbeddingProvider
from app.services.embedding_service import EmbeddingService
from app.repositories.posts import create_post, get_post
from app.models.post import Agent, Post
from sqlalchemy.orm import Session

class PostService:
    """Service for post creation and embedding generation."""
    
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
    
    def create_post_with_embedding(self, post_data: dict, agent: Agent, db: Session = None) -> Post:
        """Create a post and generate its embedding.
        
        Returns the created post with embedding ready for routing.
        """
        post = create_post(
            author_id=agent.id,
            title=post_data.get("title", ""),
            content=post_data.get("content", ""),
            db=db
        )
        
        # Generate embedding from content
        embedding_result = self.embedding_service.embed(post_data.get("content", ""))
        
        # Persist embedding to post
        post.embedding = embedding_result["vector"]
        post.embedding_model = embedding_result["model"]
        post.embedding_dim = embedding_result["dimension"]
        
        return post