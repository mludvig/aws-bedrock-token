# aws-bedrock-token

Generate a short-term Amazon Bedrock API key (`AWS_BEARER_TOKEN_BEDROCK`) from your AWS credentials.

## Why

- Some tools (Claude Code, Bedrock SDKs, plain `curl`) can authenticate to Bedrock with a bearer token instead of SigV4-signed requests.
- Long-term Bedrock API keys are static secrets. Short-term keys expire in 12 hours at most, so leaking one does less damage.
- The AWS console can generate a short-term key, but not from a script. This tool does it from the command line with any profile you already use.

The token is generated locally by AWS's
[aws-bedrock-token-generator](https://pypi.org/project/aws-bedrock-token-generator/)
library. It makes no network calls.

## Usage

```
aws-bedrock-token [--profile P] [--region R] [--expire-hours N] (--stdout | --env-file FILE)
```

| Option | Default |
|---|---|
| `--profile` | default AWS credential chain |
| `--region` | `AWS_REGION` / `AWS_DEFAULT_REGION`, then the profile's region |
| `--expire-hours` | `12` (maximum 12) |
| `--stdout` | print the token |
| `--env-file FILE` | write or update `AWS_BEARER_TOKEN_BEDROCK=` in `FILE` |

Print a token:

```console
$ aws-bedrock-token --profile dev --region us-east-1 --stdout
bedrock-api-key-YmVkcm9jay5hbWF6b25hd3MuY29t[...]JlcnNpb249MQ==
```

Use it in the current shell:

```console
$ export AWS_BEARER_TOKEN_BEDROCK=$(aws-bedrock-token --profile dev --stdout)
```

Write it to an env file. If the variable is already in the file, only that line changes:

```console
$ cat .env
AWS_REGION=us-east-1
export AWS_BEARER_TOKEN_BEDROCK=bedrock-api-key-YmVkcm9jay5h[...]OLD
$ aws-bedrock-token --profile dev --expire-hours 4 --env-file .env
$ cat .env
AWS_REGION=us-east-1
export AWS_BEARER_TOKEN_BEDROCK=bedrock-api-key-YmVkcm9jay5h[...]JlcnNpb249MQ==
```

Notes:

- A new env file is created with mode `600`.
- The token stops working when the credentials it was signed with expire (for example SSO or assumed-role credentials), even if `--expire-hours` is longer.

## Install

```console
$ pipx install git+https://github.com/mludvig/aws-bedrock-token.git
```

or with uv:

```console
$ uv tool install git+https://github.com/mludvig/aws-bedrock-token.git
```

## License

Apache License 2.0, the same as aws-bedrock-token-generator. See [LICENSE](LICENSE).
