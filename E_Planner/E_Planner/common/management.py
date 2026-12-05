from django.contrib.auth.models import Group, Permission
from django.core.management import BaseCommand

GROUP_PERMISSIONS = {
    'Organizers': ['events.add_event', 'events.change_event', 'events.delete_event', 'venues.add_venue', 'venues.change_venue', 'venues.delete_venue'],
    'Attendees': ['registrations.add_booking', 'registrations.delete_booking', 'reviews.add_review', 'reviews.change_review', 'reviews.delete_review'],
}

class Command(BaseCommand):
    help = 'Create the user groups and give each one its permissions'

    def handle(self, *args, **options):
        for group_name, codes in GROUP_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            permissions = [Permission.objects.get(content_type__app_label=code.split('.')[0], codename=code.split('.')[1]) for code in codes]
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS(f'{group_name}: {len(permissions)} permissions'))