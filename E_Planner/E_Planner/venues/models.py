from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from common.validators import letters_only, validate_image_size
from common.utils import unique_upload_path


class Venue(models.Model):
    name = models.CharField(max_length=80)
    city = models.CharField(max_length=100, validators=[letters_only])
    address = models.CharField(max_length=120)
    description = models.TextField()
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    image = models.ImageField(upload_to=unique_upload_path , blank=True ,validators=[validate_image_size])
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='venues')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        constraints = [models.UniqueConstraint(fields=['name', 'address'], name='venue_name_address_unique')]

    def __str__(self):
        return f'{self.name}, {self.address}'

    def get_absolute_url(self):
        return reverse('venues:detail', kwargs={'pk': self.pk})
