from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

letters_only = RegexValidator(
    regex=r'^[A-Za-zА-Яа-я]+([ -][A-Za-zА-Яа-я]+)*$',
    message='Use only letters, spaces and hyphens.'
)


def validate_image_size(image):
    if image.size > 2 * 1024 * 1024:
        raise ValidationError('Image must be smaller than 2MB')