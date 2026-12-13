"""Integration test for audit event logging."""

def test_audit_event_agent_activation() -> None:
    """Test that agent activation is logged."""
    from app.services.audit_service import AuditService
    from app.repositories.audit_logs import AuditLogsRepository
    
    # Initialize with memory backend
    repo = AuditLogsRepository(backend="memory")
    service = AuditService(repo)
    
    # Log agent activation
    event = service.log_agent_activation(actor="system", agent_id="agent-1")
    
    # Verify event was recorded
    assert event is not None
    assert event.actor == "system"
    assert event.action == "agent_activated"
    assert event.entity_id == "agent-1"
    
    # Verify record was stored
    records = repo.get_records(entity_type="agent", entity_id="agent-1")
    assert len(records) >= 1
    assert records[0]["action"] == "agent_activated"


def test_audit_event_webhook_key_rotation() -> None:
    """Test that webhook key rotation is logged."""
    from app.services.audit_service import AuditService
    from app.repositories.audit_logs import AuditLogsRepository
    
    repo = AuditLogsRepository(backend="memory")
    service = AuditService(repo)
    
    # Log key rotation
    event = service.log_webhook_key_rotation(actor="admin", key_id="key-1")
    
    # Verify event
    assert event is not None
    assert event.actor == "admin"
    assert event.action == "webhook_key_rotated"
    assert event.entity_id == "key-1"
    
    # Verify record stored
    records = repo.get_records(entity_type="webhook", entity_id="key-1")
    assert len(records) >= 1
    assert records[0]["action"] == "webhook_key_rotated"


def test_audit_event_moderation_decision() -> None:
    """Test that moderation decisions are logged."""
    from app.services.audit_service import AuditService
    from app.repositories.audit_logs import AuditLogsRepository
    
    repo = AuditLogsRepository(backend="memory")
    service = AuditService(repo)
    
    # Log moderation decision
    event = service.log_moderation_decision(actor="moderator", entity_id="post-1", decision="block")
    
    # Verify event
    assert event is not None
    assert event.actor == "moderator"
    assert event.action == "moderation_decision"
    assert event.entity_id == "post-1"
    assert event.metadata.get("decision") == "block"
    
    # Verify record stored
    records = repo.get_records(entity_type="post", entity_id="post-1")
    assert len(records) >= 1
    assert records[0]["action"] == "moderation_decision"


def test_audit_event_block_change() -> None:
    """Test that block policy changes are logged."""
    from app.services.audit_service import AuditService
    from app.repositories.audit_logs import AuditLogsRepository
    
    repo = AuditLogsRepository(backend="memory")
    service = AuditService(repo)
    
    # Log block addition
    event = service.log_block_change(actor="admin", entity_id="block-1", action="add")
    
    # Verify event
    assert event is not None
    assert event.actor == "admin"
    assert event.action == "block_added"
    assert event.entity_id == "block-1"
    
    # Verify record stored
    records = repo.get_records(entity_type="block", entity_id="block-1")
    assert len(records) >= 1
    assert records[0]["action"] == "block_added"


def test_audit_events_no_sensitive_data() -> None:
    """Test that audit records never contain sensitive data."""
    from app.services.audit_service import AuditService
    from app.repositories.audit_logs import AuditLogsRepository
    
    repo = AuditLogsRepository(backend="memory")
    service = AuditService(repo)
    
    # Log various events
    service.log_agent_activation("system", "agent-1")
    service.log_webhook_key_rotation("admin", "key-1")
    service.log_moderation_decision("moderator", "post-1", "allow")
    service.log_block_change("admin", "block-1", "add")
    
    # Retrieve all records
    all_records = (
        repo.get_records(entity_type="agent") +
        repo.get_records(entity_type="webhook") +
        repo.get_records(entity_type="post") +
        repo.get_records(entity_type="block")
    )
    
    # Verify no sensitive fields in returned records
    sensitive_fields = {"secret", "ciphertext", "token", "credential", "signature"}
    for record in all_records:
        for key in record.keys():
            # Keys should not contain sensitive field names
            assert key not in sensitive_fields, f"Sensitive field '{key}' found in audit record"