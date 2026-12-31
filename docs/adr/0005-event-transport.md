# ADR 0005 – Redis Streams

Accepted. PostgreSQL owns publication intent. A publisher locks one due row until Redis XADD and the database update finish. A crash may create duplicate messages. Consumers lock the source row and commit uniquely identified routing results before acknowledging. Reclaim stale pending messages with XAUTOCLAIM. Redis must use persistent storage. Recovery can requeue published rows with no routing run.
