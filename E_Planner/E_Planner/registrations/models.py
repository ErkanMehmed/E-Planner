from django.conf import settings
from django.db import models

class Booking(models.Model):
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='bookings')
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['guest', 'event'], name='unique_guest_event')]

    def __str__(self):
        return f'{self.guest} - {self.event}({self.booked_at})'
