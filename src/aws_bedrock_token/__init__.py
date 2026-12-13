"""Generate a short-lived AWS Bedrock bearer token."""

import argparse
import os
import re
import sys
from datetime import timedelta

from aws_bedrock_token_generator import provide_token
from botocore.session import Session

VAR = "AWS_BEARER_TOKEN_BEDROCK"


def write_env_file(path, token):
    line = f"{VAR}={token}\n"
    lines = []
    if os.path.exists(path):
        with open(path) as f:
            lines = f.readlines()
    pattern = re.compile(rf"^(\s*export\s+)?{VAR}=")
    for i, old in enumerate(lines):
        m = pattern.match(old)
        if m:
            lines[i] = (m.group(1) or "") + line
            break
    else:
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        lines.append(line)
    # The token is a credential: create the file owner-readable only.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.writelines(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", help="AWS profile name")
    p.add_argument("--region", help="AWS region (default: from env / profile)")
    p.add_argument("--expire-hours", type=float, default=12, help="token lifetime, max 12 (default: 12)")
    out = p.add_mutually_exclusive_group(required=True)
    out.add_argument("--stdout", action="store_true", help="print the token")
    out.add_argument("--env-file", metavar="FILE", help=f"write or update {VAR} in FILE")
    args = p.parse_args()

    if args.profile:
        os.environ["AWS_PROFILE"] = args.profile  # picked up by provide_token's botocore Session
    region = args.region or Session().get_config_variable("region")

    try:
        token = provide_token(region=region, expiry=timedelta(hours=args.expire_hours))
    except Exception as e:
        sys.exit(f"aws-bedrock-token: {e}")

    if args.stdout:
        print(token)
    else:
        write_env_file(args.env_file, token)
