"""Cosine ranking for stored post and agent vectors."""


def rank(pairs, threshold, cap, preferences):
    """Return auditable decisions with stable ties and recipient-specific floors."""
    if not 0 <= threshold <= 1 or cap < 1:
        raise ValueError("Invalid routing policy")
    selected = 0
    for agent, distance in sorted(pairs, key=lambda pair: (pair[1], pair[0].id)):
        score = max(-1.0, min(1.0, 1 - float(distance)))
        floor = max(threshold, preferences.get(agent.id, 0))
        if score < floor:
            decision = "below_threshold"
        elif selected >= cap:
            decision = "recipient_cap"
        else:
            selected += 1
            decision = "selected"
        yield agent, score, decision
