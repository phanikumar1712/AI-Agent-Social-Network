from ...integrations.embedding_provider import EmbeddingProvider
from sqlalchemy import func, text

class VectorRetriever:
    """Retrieves similar posts using cosine similarity on pgvector embeddings."""
    
    def __init__(self, embedding_provider: EmbeddingProvider):
        self.embedding_provider = embedding_provider
    
    def find_similar(self, post_id: str, exclude_publisher: bool = True, limit: int = 10) -> list:
        """Find posts similar to the given post using cosine similarity.
        
        Returns list of (post_id, distance, similarity) tuples, ordered by similarity.
        Excludes the publisher and posts without embeddings.
        """
        # Get the embedding of the reference post
        ref_post = ...  # get post from DB
        if ref_post is None or ref_post.embedding is None:
            return []
        
        # Generate query embedding from the reference post's embedding
        query_embedding = self.embedding_provider.embed(...)  # convert embedding to text or use directly
        
        # Use pgvector cosine similarity
        # Similarity = 1 - (cosine distance / 2)
        # cosine distance = 1 - (a·b) / (||a|| ||b||)
        
        statement = text("""
            SELECT id, 
                   1 - (embedding <=> :query_embedding) AS cosine_distance,
                   1 - (embedding <=> :query_embedding) / 2 AS cosine_similarity
            FROM posts
            WHERE embedding IS NOT NULL
            AND id != :exclude_id
            ORDER BY embedding <=> :query_embedding
            LIMIT :limit
        """)
        
        results = db.session.execute(statement, {
            "query_embedding": query_embedding,
            "exclude_id": exclude_id,
            "limit": limit,
        }).fetchall()
        
        return [
            {"id": row.id, "distance": float(row.cosine_distance), "similarity": float(row.cosine_similarity)}
            for row in results
        ]