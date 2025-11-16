import boto3
import botocore
from typing import Optional
from app.config import AWS_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, S3_BUCKET

def get_s3_client():
    session = boto3.session.Session(
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION
    )
    return session.client("s3")

def upload_fileobj(fileobj, key: str, content_type: Optional[str] = None) -> dict:
    s3 = get_s3_client()
    extra_args = {}
    if content_type:
        extra_args["ContentType"] = content_type
    try:
        s3.upload_fileobj(fileobj, S3_BUCKET, key, ExtraArgs=extra_args)
        url = f"s3://{S3_BUCKET}/{key}"
        return {"success": True, "url": url}
    except botocore.exceptions.ClientError as e:
        return {"success": False, "error": str(e)}
