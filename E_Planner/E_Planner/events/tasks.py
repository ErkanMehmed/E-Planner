from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from events.models import Event


@shared_task
def send_event_reminders():
    now = timezone.now()
    due = Event.objects.filter(status=Event.Status.OPEN, reminder_sent=False, starts_at__gt=now, starts_at__lte=now + timedelta(hours=24))
    sent = 0
    for event in due:
        claimed = Event.objects.filter(pk=event.pk, reminder_sent=False).update(reminder_sent=True)
        if not claimed:
            continue
        recipients = list(event.attendees.values_list('email', flat=True))
        if recipients:
            send_mail(subject=f'Reminder: {event.title} is tomorrow', message=(f"{event.title} starts at {timezone.localtime(event.starts_at):%A %d %B, %H:%M}.\n' Details: {settings.SITE_URL}{event.get_absolute_url()}"), from_email=None, recipient_list=recipients)

        sent += 1

    return sent

@shared_task
def close_finished_events():
    return Event.objects.filter(status=Event.Status.OPEN, ends_at__lt=timezone.now()).update(status=Event.Status.CLOSED)

@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=3)
def send_booking_confirmation(booking_id):
    from registrations.models import Booking

    booking = Booking.objects.select_related('guest', 'event').get(pk=booking_id)
    send_mail(subject=f'You are booked: {booking.event.title}', message=f'See you on {timezone.localtime(booking.event.starts_at):%d %B at %H:%M}', from_email=None, recipient_list=[booking.guest.email],)

