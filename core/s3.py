import boto3
import logging
from botocore.exceptions import ClientError
from config import CFG
from fastapi import UploadFile
from six import BytesIO

logger = logging.getLogger(__name__)


class S3(object):
    def __init__(self):
        self._s3 = boto3.client(
            "s3",
            aws_access_key_id=CFG.s3.ak,
            aws_secret_access_key=CFG.s3.sk,
            endpoint_url=CFG.s3.endpoint,
            region_name=CFG.s3.region,
            use_ssl=False,
        )
        boto3.set_stream_logger(name="", level=CFG.log.level.upper())

    def __del__(self):
        pass

    async def upload(self, file: UploadFile, remote_file_path: str) -> bool:
        try:
            file_data = await file.read()
            file_stream = BytesIO(file_data)
            self._s3.put_object(
                Bucket=CFG.s3.bucket,
                Key=remote_file_path,
                Body=file_stream,
            )
            return True
        except Exception as e:
            self._log_error(e)
            return False

    def download(self, remote_file_path, local_file_path):
        try:
            self._s3.download_file(CFG.s3.bucket, remote_file_path, local_file_path)
        except Exception as e:
            self._log_error(e)

    def rename(self, old_name, new_name):
        try:
            self._s3.copy_object(
                CopySource={"Bucket": CFG.s3.bucket, "Key": old_name},
                Bucket=CFG.s3.bucket,
                Key=new_name,
            )
            self._s3.delete_object(Bucket=CFG.s3.bucket, Key=old_name)
        except Exception as e:
            self._log_error(e)

    def get_presigned_url(self, remote_file_path):
        try:
            url = self._s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": CFG.s3.bucket,
                    "Key": remote_file_path,
                },
                ExpiresIn=CFG.s3.timeout,
            )
            return url
        except Exception as e:
            self._log_error(e)

    def list_objects(self, remote_file_path=None):
        try:
            paginator = self._s3.get_paginator("list_objects_v2")
            iterator = paginator.paginate(
                Bucket=CFG.s3.bucket,
                Prefix=remote_file_path if remote_file_path else "",
            )
        except Exception as e:
            self._log_error(e)

        objects = []
        for response in iterator:
            if "Contents" in response:
                objects += response["Contents"]

        return objects

    def delete_objects(self, remote_file_path=None):
        objects = self.list_objects(remote_file_path)
        for obj in objects:
            self._delete_objects(obj["Key"])

    def _delete_objects(self, key):
        try:
            self._s3.delete_object(Bucket=CFG.s3.bucket, Key=key)
        except Exception as e:
            self._log_error(e)

    def _log_error(self, e):
        if e is ClientError:
            if e.response["ResponseMetadata"]["HTTPStatusCode"] // 100 == 4:
                logger.error("Invalid parameter")
            elif e.response["ResponseMetadata"]["HTTPStatusCode"] // 100 == 5:
                logger.error("Internal server error")
            else:
                logger.error("Other s3 errors")
            logger.error(e.response)
        else:
            logger.error("Unkown error: " + str(e))

        raise e


s3 = S3()
