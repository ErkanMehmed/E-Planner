from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import Q, F
from django.urls import reverse
from django.utils import timezone
from common.validators import validate_image_size
from common.utils import unique_upload_path


class NotBookable(Exception):
    pass


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def upcoming(self):
        return self.filter(status=Event.Status.OPEN, starts_at__gte=timezone.now())


class Event(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        CLOSED = 'closed', 'Closed'
        CANCELLED = 'cancelled', 'Cancelled'

    title = models.CharField(max_length=100)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    max_attendees = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    venue = models.ForeignKey('venues.Venue', on_delete=models.PROTECT, related_name='events')
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organized_events')
    categories = models.ManyToManyField('Category', related_name='events', blank=True)
    attendees = models.ManyToManyField(settings.AUTH_USER_MODEL, through='registrations.Booking', related_name='joined_events')
    image = models.ImageField(upload_to=unique_upload_path, blank=True, validators=[validate_image_size])
    description = models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ['starts_at']
        constraints = [models.CheckConstraint(condition=Q(ends_at__gt=F('starts_at')), name='time_of_event')]
        indexes = [models.Index(fields=['status', 'starts_at'])]

    def book(self, guest):
        with transaction.atomic():
            event = type(self).objects.select_for_update().get(pk=self.pk)
            if event.status != self.Status.OPEN or event.starts_at < timezone.now():
                raise NotBookable('This event is not open for booking')
            if event.bookings.filter(guest=guest).exists():
                return False
            if event.bookings.count() >= event.max_attendees:
                raise NotBookable('This event is full')

            booking = event.bookings.create(guest=guest)
            from events.tasks import send_booking_confirmation
            transaction.on_commit(lambda: send_booking_confirmation.delay(booking.pk), robust=True)
            return True

    def can_be_reviewed_by(self, user):
        if not user.is_authenticated:
            return False
        return (self.ends_at <= timezone.now() and self.organizer_id != user.id and self.bookings.filter(guest=user).exists() and not self.reviews.filter(author=user).exists())

    def clean(self):
        errors = {}
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            errors['ends_at'] = 'The event cannot ends before the start time.'
        if self.venue_id and self.max_attendees and self.max_attendees > self.venue.capacity:
            errors['max_attendees'] = 'The maximum guests can not be exceeded.'
        if errors:
            raise ValidationError(errors)

    def get_absolute_url(self):
        return reverse('events:detail', kwargs={'pk': self.pk})

    def __str__(self):
        return self.title


