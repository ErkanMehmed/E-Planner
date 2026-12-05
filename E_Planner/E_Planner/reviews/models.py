from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Review(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='writen_reviews')
    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['author', 'event'], name='unique_author_event'), models.CheckConstraint(condition=Q(rating__gte=1) & Q(rating__lte=5), name='review_rating_1_and_5',),]

    def clean(self):
        if not (self.author_id and self.event_id):
            return

        if self.event.ends_at > timezone.now():
            raise ValidationError('You can only review your event after it has finished')

        if self.event.organizer_id == self.author_id:
            raise ValidationError('You cannot review your own event')

        if not self.event.bookings.filter(guest_id=self.author_id).exists():
            raise ValidationError('Only guests who booked this event can review it')

        duplicate = Review.objects.filter(author_id=self.author_id, event_id=self.event_id)
        if duplicate.exclude(pk=self.pk).exists():
            raise ValidationError('You have already reviewed this event')

    def __str__(self):
        return f'{self.author} on {self.event}: {self.rating}/5'
