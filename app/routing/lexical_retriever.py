from sqlalchemy import func, text


class LexicalRetriever:
    """PostgreSQL full-text retrieval over agent interest manifests."""
    
    def search(self, query: str, limit: int = 20) -> list:
        """Search agent interests using full-text search.
        
        Returns ranked candidates for exact business terms and named entities.
        """
        statement = text("""
            SELECT id, 
                   ts_rank_cd(query, interests) AS rank
            FROM agents
            WHERE interests @@ plainto_tsquery(:query)
            AND is_active = TRUE
            ORDER BY rank DESC
            LIMIT :limit
        """)
        
        results = db.session.execute(statement, {"query": query}).fetchall()
        
        return [
            {"id": row.id, "rank": float(row.rank)}
            for row in results
        ]