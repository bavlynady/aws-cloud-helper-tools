import argparse
import base64
import binascii


def aws_account_from_aws_key_id(aws_key_id):
    trimmed_aws_key_id = aws_key_id[4:]
    decoded = base64.b32decode(trimmed_aws_key_id)
    first_six_bytes = decoded[0:6]

    value = int.from_bytes(first_six_bytes, byteorder="big", signed=False)
    mask = int.from_bytes(binascii.unhexlify(b"7fffffffff80"), byteorder="big", signed=False)

    return (value & mask) >> 7


def main():
    parser = argparse.ArgumentParser(description="Extract AWS account ID from an AWS access key ID.")
    parser.add_argument("aws_key_id", help="AWS key ID, for example ASIAQNZGKIQY56JQ7WML")
    args = parser.parse_args()

    account_id = aws_account_from_aws_key_id(args.aws_key_id)
    print("account id:" + "{:012d}".format(account_id))


if __name__ == "__main__":
    main()
