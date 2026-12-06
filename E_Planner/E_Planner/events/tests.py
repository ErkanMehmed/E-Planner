from datetime import timedelta
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from venues.models import Venue
from events.models import Event, NotBookable
from events.tasks import send_event_reminders

UserModel = get_user_model()

class EventTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('setup_groups')
        cls.organizer = UserModel.objects.create_user('organizer', 'organizer@example.com', 'pass12345')
        cls.attendee = UserModel.objects.create_user('attendee', 'attendee@example.com', 'pass12345')
        cls.attendee2 = UserModel.objects.create_user('attendee2', 'attendee2@example.com', 'pass12345')
        cls.organizer.groups.add(Group.objects.get(name='Organizers'))
        cls.attendee.groups.add(Group.objects.get(name='Attendees'))
        cls.venue = Venue.objects.create(name='Venue', address='Main St 1', capacity=10)
        start = timezone.now() + timedelta(days=2)
        cls.event = Event.objects.create(title='Pasta night', organizer=cls.organizer, venue=cls.venue, starts_at=start, ends_at=start + timedelta(hours=2), max_attendees=5,)

class EventAccessTests(EventTestCase):
    def test_anonymous_is_sent_to_login(self):
        url = reverse('events:create')
        self.assertRedirects(self.client.get(url), f"{reverse('accounts:login')}?next={url}")

    def test_only_the_owner_can_edit(self):
        url = reverse('events:edit', args=[self.event.pk])
        self.client.force_login(self.attendee)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.organizer)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_reminder_goes_out_once(self):
        soon = timezone.now() + timedelta(hours=5)
        Event.objects.filter(pk=self.event.pk).update(starts_at=soon, ends_at=soon + timedelta(hours=2))
        self.event.bookings.create(guest=self.guest)
        self.assertEqual(send_event_reminders(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(send_event_reminders(), 0)

class RegistrationBookingRuleTests(EventTestCase):
    def test_booking_creates_one_row_and_sends_a_confirmation(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(self.event.book(self.attendee))
        self.assertEqual(self.event.bookings.count(), 1)
        self.assertEqual(mail.outbox[0].to, [self.attendee.email])

    def test_full_event_raises(self):
        Event.objects.filter(pk=self.event.pk).update(max_attendees=1)
        self.event.refresh_from_db()
        self.event.book(self.attendee)
        with self.assertRaises(NotBookable):
            self.event.book(self.attendee2)

class EventApiTests(APITestCase):
    def test_list_is_public(self):
        response = self.client.get(reverse('events:api-list'))
        self.assertEqual(response.status_code, 200)

    def test_organizer_cannot_book(self):
        self.client.force_authenticate(self.organizer)
        self.assertEqual(self.client.post(reverse('events:event-register',  args=[self.event.pk])).status_code, 403)
