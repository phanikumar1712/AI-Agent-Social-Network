from ...models.outbox_event import OutboxEvent


class RoutingRun:
    """Model for a routing run with pipeline, model, and threshold metadata."""
    
    def __init__(self, run_id: str, post_id: str, threshold: float, 
                 model_name: str, candidate_count: int, selected_count: int):
        self.run_id = run_id
        self.post_id = post_id
        self.threshold = threshold
        self.model_name = model_name
        self.candidate_count = candidate_count
        self.selected_count = selected_count
        self.status = "pending"