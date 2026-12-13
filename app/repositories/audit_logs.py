"""Audit logs repository for append-only audit trail."""

from typing import List, Optional, Dict, Any
from datetime import datetime


class AuditLogsRepository:
    """Append-only audit log repository.
    
    Records are never mutated or deleted; only appended.
    Access is read-only for investigation and compliance.
    """
    
    def __init__(self, backend: str = "memory"):
        self.backend = backend
        self._records: List[Dict[str, Any]] = []
    
    def record(self, record: Dict[str, Any]) -> str:
        """Append a single audit record. Returns the record ID."""
        # Assign unique ID and timestamp
        record_id = f"audit-{datetime.utcnow().isoformat()}"
        record["id"] = record_id
        record["created_at"] = datetime.utcnow().isoformat()
        
        # Append-only: never mutate existing records
        self._records.append(record)
        
        # In production: also persist to immutable storage (DB, S3, etc.)
        return record_id
    
    def get_records(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve audit records (read-only, filtered).
        
        Returns records matching criteria, sorted newest first.
        Never returns raw secrets, full sensitive payloads, or credentials.
        """
        filtered = self._records
        
        if entity_type:
            filtered = [r for r in filtered if r.get("entity_type") == entity_type]
        
        if entity_id:
            filtered = [r for r in filtered if r.get("entity_id") == entity_id]
        
        if actor:
            filtered = [r for r in filtered if r.get("actor") == actor]
        
        if start_time:
            filtered = [r for r in filtered if r.get("created_at", "") >= start_time.isoformat()]
        
        if end_time:
            filtered = [r for r in filtered if r.get("created_at", "") <= end_time.isoformat()]
        
        # Sort by timestamp, newest first
        filtered.sort(key=lambda r: r.get("created_at", ""), reverse=True)
        
        # Remove sensitive fields before returning
        sanitized = []
        for record in filtered:
            sanitized_record = {
                k: v for k, v in record.items()
                if k not in ("secret", "ciphertext", "token", "credential", "signature")
            }
            sanitized.append(sanitized_record)
        
        return sanitized
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single audit record by ID."""
        for record in self._records:
            if record.get("id") == record_id:
                # Return sanitized version
                return {
                    k: v for k, v in record.items()
                    if k not in ("secret", "ciphertext", "token", "credential", "signature")
                }
        return None