from functools import lru_cache
from typing import Any


@lru_cache
def client(service_name: str) -> Any:
    import boto3

    return boto3.client(service_name)


@lru_cache
def resource(service_name: str) -> Any:
    import boto3

    return boto3.resource(service_name)

