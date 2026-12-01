import os


def load_gemini_key(client=None) -> None:
    """Use GEMINI_API_KEY if it is set. Otherwise read it from AWS Parameter Store
    (name in GEMINI_KEY_PARAMETER) with the instance's IAM role. No key is stored in code or files."""
    if os.environ.get("GEMINI_API_KEY"):
        return
    name = os.environ.get("GEMINI_KEY_PARAMETER")
    if not name:
        return
    if client is None:
        import boto3

        client = boto3.client("ssm")
    os.environ["GEMINI_API_KEY"] = client.get_parameter(Name=name, WithDecryption=True)["Parameter"]["Value"]

