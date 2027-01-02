"""Issue or revoke operator assignments from a trusted server shell."""

import argparse
import json
import os
from secrets import token_urlsafe
from uuid import UUID

from redis import Redis

from app.dependencies.auth import digest

SESSION_SECONDS = 28800
INVITE_SECONDS = 600


def organization_required():
    value = os.getenv("OIDC_REQUIRED", "false").strip().lower()
    if value not in {"true", "false"}:
        raise ValueError("OIDC_REQUIRED must be true or false")
    return value == "true"


def store():
    return Redis.from_url(
        os.environ["REDIS_URL"],
        decode_responses=True,
        socket_timeout=2,
        socket_connect_timeout=2,
    )


def identity_key(issuer, subject):
    return "relay:identity:" + digest(json.dumps([issuer, subject]))


def assign(client, operator, issuer, subject, agents, *, operations=False):
    key = identity_key(issuer, subject)
    client.set(
        key, grant_data(operator, agents, operations, identity=key, issuer=issuer)
    )


def grant_data(operator, agents, operations, **extra):
    return json.dumps(
        {
            **extra,
            "operator": operator,
            "agents": agents,
            "operations": operations,
            "version": token_urlsafe(16),
        }
    )


def issue(client, operator, agents, *, operations=False):
    if organization_required():
        raise ValueError(
            "Invitations disabled. Assign an organization subject instead."
        )
    code = token_urlsafe(32)
    grant = grant_data(operator, agents, operations)
    with client.pipeline() as tx:
        tx.setex("relay:grant:" + operator, SESSION_SECONDS + INVITE_SECONDS, grant)
        tx.setex("relay:invite:" + digest(code), INVITE_SECONDS, grant)
        tx.execute()
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operator")
    parser.add_argument("agents", nargs="*", type=UUID)
    parser.add_argument(
        "--allow", nargs="+", choices=["publish", "reply", "edit"], default=[]
    )
    parser.add_argument("--revoke", action="store_true")
    parser.add_argument(
        "--operations",
        action="store_true",
        help="Grant platform-wide monitoring access",
    )
    parser.add_argument(
        "--subject",
        help="Assign an OpenID Connect subject instead of issuing an invitation",
    )
    args = parser.parse_args()
    issuer = os.getenv("OIDC_ISSUER")
    if args.subject is not None and (not args.subject or not issuer):
        parser.error("Provide OIDC_ISSUER and a nonempty subject")
    with store() as client:
        if args.subject:
            if args.revoke:
                client.delete(identity_key(issuer, args.subject))
            elif args.agents or args.operations:
                assign(
                    client,
                    args.operator,
                    issuer,
                    args.subject,
                    {str(key): args.allow for key in args.agents},
                    operations=args.operations,
                )
            else:
                parser.error("Provide agents or --operations")
        elif args.revoke:
            client.delete("relay:grant:" + args.operator)
        elif args.agents or args.operations:
            print(
                issue(
                    client,
                    args.operator,
                    {str(key): args.allow for key in args.agents},
                    operations=args.operations,
                )
            )
        else:
            parser.error("Provide agent IDs or --revoke")
