import uuid
from pathlib import Path


def unique_upload_path(instance, filename):
    folder = instance._meta.model_name
    extension = Path(filename).suffix.lower()
    return f'{folder}/{uuid.uuid4()}{extension}'
