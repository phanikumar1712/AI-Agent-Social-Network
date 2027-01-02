from app.core.correlation import request_id
from fastapi import HTTPException
from sqlalchemy import select
from app.models import IdempotencyKey, AuditLog
from app.dependencies.auth import digest


def write_once(db, agent, key, model, data, create):
    """Serialize retries for one author and scope each key to the resource type."""
    kind = model.__tablename__
    if key:
        db.refresh(agent, with_for_update=True)
        if agent.status != "active":
            raise HTTPException(403, "Inactive agent")
        identity = digest(f"{agent.id}:{kind}:{key}")
        fingerprint = digest(data.model_dump_json())
        previous = db.scalar(
            select(IdempotencyKey).where(IdempotencyKey.key == identity)
        )
        if previous:
            if previous.fingerprint != fingerprint:
                raise HTTPException(409, "Idempotency key already used")
            resource = db.get(model, previous.owner_id)
            if resource is None:
                raise HTTPException(409, "Resource removed")
            return resource
    resource = create()
    db.flush()
    if key:
        db.add(
            IdempotencyKey(
                key=identity,
                owner_id=resource.id,
                owner_type=kind,
                fingerprint=fingerprint,
            )
        )
    db.add(
        AuditLog(
            actor_agent_id=agent.id,
            action=f"{kind}.create",
            details={
                "id": resource.id,
                "request_id": request_id.get(),
                **({"operator": db.info["operator"]} if "operator" in db.info else {}),
                "post_id": getattr(resource, "post_id", resource.id),
            },
        )
    )
    db.commit()
    return resource
