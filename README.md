# AWS Cloud Helper Tools

Small Python utilities for AWS assessment and inventory workflows. This repository groups three independent helpers:

- `aws_account_from_keyid.py`: extract the AWS account ID encoded in an AWS access key ID.
- `get_aws_region_byip.py`: identify whether an IPv4/IPv6 address belongs to AWS and show the matching region, service, and subnet.
- `parse_lambda_metadata.py`: parse concatenated AWS Lambda metadata from SVG, XML, text, or stdin into readable output.

## Requirements

- Python 3.8+.
- `requests library` for `get_aws_region_byip.py`.

`aws_account_from_keyid.py` and `parse_lambda_metadata.py` use only the Python standard library.

## Installation

Clone or copy this repository:

```bash
cd aws-cloud-helper-tools
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Without a virtual environment:

```bash
python3 -m pip install requests
```

## Tool: aws_account_from_keyid.py

Extracts the 12-digit AWS account ID embedded in an AWS access key ID.

This works offline and does not require AWS API access. It does not validate whether the key is active, who owns it, or whether the matching secret key exists.

Usage:

```bash
python3 aws_account_from_keyid.py ASIAQNZGKIQY56JQ7WML
```

Example output:

```text
account id:123456789012
```

Use this when you find an AWS access key ID and need the account number for scoping, reporting, or follow-up validation.

## Tool: get_aws_region_byip.py

Fetches the public AWS IP ranges, checks an IPv4 or IPv6 address against the ranges, and prints the most specific matching AWS subnet.

It also downloads region metadata so the output includes both the region code and the friendly region name.

Usage:

```bash
python3 get_aws_region_byip.py 54.241.40.178
```

IPv6 example:

```bash
python3 get_aws_region_byip.py 2620:107:300f::3e35:3
```

Example output:

```text
--- AWS IP Found ---
Region: US West (N. California)
Region code: us-west-1
Service: AMAZON
Subnet: 54.240.0.0/12
```

If the address is not in the published AWS ranges, the script prints:

```text
Not an AWS IP or not found in ranges.
```

## Tool: parse_lambda_metadata.py

Parses Lambda runtime/environment metadata from raw text, SVG, XML, or stdin. This is useful when metadata was copied from a rendered page, exported as SVG/XML, or concatenated without clean line breaks.

The parser:

- Extracts text from XML/SVG when possible.
- Falls back to tag stripping when XML parsing fails.
- Recognizes common Lambda environment keys such as `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_REGION`, `AWS_LAMBDA_FUNCTION_NAME`, and runtime paths.
- Redacts secret-like values by default.
- Supports table, JSON, and `.env` style output.

Read from a file:

```bash
python3 parse_lambda_metadata.py lambda_metadata.svg
```

Read from stdin:

```bash
cat lambda_metadata.txt | python3 parse_lambda_metadata.py
```

Write JSON:

```bash
python3 parse_lambda_metadata.py lambda_metadata.svg --format json
```

Write `.env` style output:

```bash
python3 parse_lambda_metadata.py lambda_metadata.svg --format env
```

Show full secret/token values instead of redacting them:

```bash
python3 parse_lambda_metadata.py lambda_metadata.svg --show-secrets
```

## Security Notes

- `parse_lambda_metadata.py --show-secrets` can expose AWS credentials and session tokens.
- Use only in environments where you have authorization.

