import json
import urllib.parse
import boto3

from validator import validate_batch

s3_client = boto3.client("s3")


def lambda_handler(event, context):
    """
    AWS Lambda entrypoint triggered by S3 ObjectCreated events.
    Validates incoming JSON batch and logs quality/reconciliation summary.
    """
    summaries = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        obj = s3_client.get_object(Bucket=bucket, Key=key)
        payload = json.loads(obj["Body"].read().decode("utf-8"))

        result = validate_batch(payload)
        summaries.append(
            {
                "s3_uri": f"s3://{bucket}/{key}",
                "source_count": result.source_count,
                "valid_count": len(result.valid_records),
                "quarantined_count": len(result.quarantined_records),
            }
        )
    return {"statusCode": 200, "body": json.dumps(summaries)}
