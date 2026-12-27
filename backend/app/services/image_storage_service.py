import io
import uuid
from typing import Optional
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError, EndpointConnectionError
from app.core.config import settings
from app.core.logging import logger


class ImageStorageService:
    def __init__(self):
        self.endpoint_url = settings.S3_ENDPOINT
        self.bucket_name = settings.S3_BUCKET_NAME
        self._client = None
        self._bucket_checked = False

    @property
    def client(self):
        if self._client is None:
            self._client = boto3.client(
                "s3",
                endpoint_url=self.endpoint_url,
                aws_access_key_id=settings.S3_ACCESS_KEY,
                aws_secret_access_key=settings.S3_SECRET_KEY,
                region_name=settings.S3_REGION,
                config=Config(signature_version="s3v4"),
            )
        return self._client

    def ensure_bucket(self):
        if self._bucket_checked:
            return
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
            self._bucket_checked = True
        except (ClientError, EndpointConnectionError) as e:
            try:
                self.client.create_bucket(Bucket=self.bucket_name)
                logger.info(f"Created S3 bucket: {self.bucket_name}")
                self._bucket_checked = True
            except Exception as ex:
                logger.warning(f"Could not connect/create S3 bucket {self.bucket_name}: {ex}")

    def upload_image(
        self,
        file_bytes: bytes,
        content_type: str,
        user_id: uuid.UUID,
        category: str = "skin_analysis"
    ) -> str:
        self.ensure_bucket()
        ext = "jpg"
        if "png" in content_type:
            ext = "png"
        elif "webp" in content_type:
            ext = "webp"

        object_key = f"users/{user_id}/{category}/{uuid.uuid4()}.{ext}"
        try:
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=file_bytes,
                ContentType=content_type
            )
        except Exception as e:
            logger.error(f"Failed to upload to S3: {e}")
        return object_key

    def get_presigned_url(self, object_key: str, expires_in: int = 3600) -> str:
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": object_key},
                ExpiresIn=expires_in
            )
            return url
        except Exception as e:
            logger.debug(f"Could not generate presigned url: {e}")
            return f"{self.endpoint_url}/{self.bucket_name}/{object_key}"

    def get_image_bytes(self, object_key: str) -> Optional[bytes]:
        try:
            response = self.client.get_object(Bucket=self.bucket_name, Key=object_key)
            return response["Body"].read()
        except Exception as e:
            logger.error(f"Failed to read image bytes for {object_key}: {e}")
            return None


image_storage = ImageStorageService()
