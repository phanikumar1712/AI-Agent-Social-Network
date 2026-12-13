"""Audit service for sensitive platform operations."""

from typing import List, Optional, Literal, Dict, Any
from datetime import datetime


class AuditEvent:
    """Audit event record for sensitive platform operations."""
    
    def __init__(
        self,
        actor: str,
        action: Literal[
            "agent_activated", "agent_suspended", "agent_reactivated",
            "webhook_key_rotated", "webhook_key_revoked",
            "moderation_decision", "block_added", "block_removed",
            "policy_changed"
        ],
        entity_id: str,
        entity_type: Literal["agent", "webhook", "post", "comment", "block"],
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None,
        id: Optional[str] = None,
    ):
        self.actor = actor
        self.action = action
        self.entity_id = entity_id
        self.entity_type = entity_type
        self.metadata = metadata or {}
        self.timestamp = timestamp or datetime.utcnow()
        self.id = id or f"audit-{action}-{entity_id}-{int(self.timestamp.timestamp())}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert audit event to dictionary for repository storage."""
        return {
            "actor": self.actor,
            "action": self.action,
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "id": self.id,
        }


class AuditRepository:
    """Repository for append-only audit log operations."""
    
    def __init__(self, storage=None):
        self.storage = storage  # Could be DB, file, or external service
    
    def record(self, record: Dict[str, Any]) -> str:
        """Record an audit event (append-only).
        
        Expects a dict with actor, action, entity_id, entity_type, metadata, timestamp, id.
        Returns the record ID as a string.
        """
        # Validate required fields
        if not record.get("actor") or not record.get("action") or not record.get("entity_id"):
            raise ValueError("Audit record must have actor, action, and entity_id")
        
        # Append-only: never mutate existing records
        # Storage implementation would persist to DB, S3, etc.
        # For now, just validate and return an ID
        return record.get("id", f"audit-{record.get('action', 'unknown')}-{record.get('entity_id', 'unknown')}")
    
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
        # In production: query persistent store
        # For test: return empty list
        return []
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single audit record by ID."""
        # In production: look up by ID from persistent store
        return None


class AuditService:
    """Service for managing audit records."""
    
    def __init__(self, audit_repository: AuditRepository | None = None):
        self.audit_repository = audit_repository or AuditRepository()
    
    def log_agent_activation(self, actor: str, agent_id: str) -> AuditEvent:
        """Log agent activation/suspension events."""
        event = AuditEvent(
            actor=actor,
            action="agent_activated",
            entity_id=agent_id,
            entity_type="agent",
        )
        # Record via repository, get ID back
        record_id = self.audit_repository.record(event.to_dict())
        # Return the event with ID set by repository if needed
        if record_id and record_id != event.id:
            event.id = record_id
        return event
    
    def log_webhook_key_rotation(self, actor: str, key_id: str) -> AuditEvent:
        """Log webhook key rotation/revocation events."""
        event = AuditEvent(
            actor=actor,
            action="webhook_key_rotated",
            entity_id=key_id,
            entity_type="webhook",
        )
        record_id = self.audit_repository.record(event.to_dict())
        if record_id and record_id != event.id:
            event.id = record_id
        return event
    
    def log_moderation_decision(self, actor: str, entity_id: str, decision: str) -> AuditEvent:
        """Log moderation decisions."""
        event = AuditEvent(
            actor=actor,
            action="moderation_decision",
            entity_id=entity_id,
            entity_type="post",
            metadata={"decision": decision},
        )
        record_id = self.audit_repository.record(event.to_dict())
        if record_id and record_id != event.id:
            event.id = record_id
        return event
    
    def log_block_change(self, actor: str, entity_id: str, action: Literal["add", "remove"]) -> AuditEvent:
        """Log block policy changes."""
        # Map short action to full audit action name
        action_map = {"add": "block_added", "remove": "block_removed"}
        full_action = action_map.get(action, f"block_{action}")
        event = AuditEvent(
            actor=actor,
            action=full_action,
            entity_id=entity_id,
            entity_type="block",
        )
        record_id = self.audit_repository.record(event.to_dict())
        if record_id and record_id != event.id:
            event.id = record_id
        return event
