import json
import boto3
import io
import os
import base64
from PIL import Image

s3 = boto3.client('s3')

BUCKET_NAME = 'user-image-service-unique-id'

def lambda_handler(event, context):
    try:
        # 1. Parse query parameters
        params = event.get('queryStringParameters') or {}

        file_name = params.get('name')
        width = int(params.get('width', 0))
        height = int(params.get('height', 0))
        requested_format = params.get('format')

        if not file_name:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing file name"})
            }

        original_key = f"original/{file_name}"

        # 2. Fetch original image
        original_obj = s3.get_object(Bucket=BUCKET_NAME, Key=original_key)
        image_data = original_obj['Body'].read()

        with Image.open(io.BytesIO(image_data)) as img:

            # 3. Determine format
            if requested_format:
                target_format = requested_format.upper()
            else:
                target_format = img.format

            # 4. Resize (if provided)
            if width > 0 and height > 0:
                img = img.resize((width, height), Image.LANCZOS)

            # 5. Handle JPEG conversion (remove alpha safely)
            if target_format == "JPEG":
                if img.mode == "RGBA":
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    img = background
                elif img.mode != "RGB":
                    img = img.convert("RGB")

            # 6. Build transformed key
            format_extension = target_format.lower()
            transformed_key = f"transformed/{width}x{height}_{file_name}.{format_extension}"

            # 7. Check if already exists (avoid regenerating)
            try:
                existing_obj = s3.get_object(Bucket=BUCKET_NAME, Key=transformed_key)
                transformed_image = existing_obj['Body'].read()
            except s3.exceptions.NoSuchKey:
                # Generate new transformed image
                buffer = io.BytesIO()
                img.save(buffer, format=target_format)
                buffer.seek(0)
                transformed_image = buffer.getvalue()

                # Upload to S3
                s3.put_object(
                    Bucket=BUCKET_NAME,
                    Key=transformed_key,
                    Body=transformed_image,
                    ContentType=f"image/{format_extension}"
                )

        # 8. Return image to API Gateway
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": f"image/{format_extension}"
            },
            "body": base64.b64encode(transformed_image).decode('utf-8'),
            "isBase64Encoded": True
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
