"""Issue or revoke temporary operator assignments from a trusted server shell."""

import argparse
import json
import os
from secrets import token_urlsafe
from uuid import UUID

from redis import Redis

from app.dependencies.auth import digest

SESSION_SECONDS = 28800
INVITE_SECONDS = 600


def store():
    return Redis.from_url(
        os.environ["REDIS_URL"],
        decode_responses=True,
        socket_timeout=2,
        socket_connect_timeout=2,
    )


def issue(client, operator, agents, *, operations=False):
    code = token_urlsafe(32)
    grant = json.dumps(
        {
            "operator": operator,
            "agents": agents,
            "operations": operations,
            "version": token_urlsafe(16),
        }
    )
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
    args = parser.parse_args()
    with store() as client:
        if args.revoke:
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
