"""Redis Streams adapter for decoded Redis clients."""

from uuid import uuid4


class RedisStreams:
    def __init__(self, client):
        self.client = client
        self.consumer = str(uuid4())

    def add_entry(self, stream_key, data):
        return self.client.xadd(stream_key, data)

    def read_group(self, group_name, stream_name, count=1):
        batches = self.client.xreadgroup(
            group_name, self.consumer, {stream_name: ">"}, count=count
        )
        return [
            {"id": key, "data": fields} for _, batch in batches for key, fields in batch
        ]

    def acknowledge(self, group_name, stream_name, message_id):
        return self.client.xack(stream_name, group_name, message_id)

    def claim_stale(self, group_name, stream_name, min_idle_time):
        rows = self.client.xautoclaim(
            stream_name, group_name, self.consumer, min_idle_time
        )[1]
        return [{"id": key, "data": fields} for key, fields in rows]
