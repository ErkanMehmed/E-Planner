from django import forms
from django.utils import timezone

from events.models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        exclude = ['organizer', 'status', 'attendees', 'created_at']
        labels = {
            'title': 'Event Title',
            'description': 'Description',
            'max_attendees': 'Maximum attendees',
        }
        help_texts = {
            'max_attendees': "Cannot be higher than the venue's capacity.",
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Enter event title'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe your event'}),
            'starts_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'ends_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'categories': forms.CheckboxSelectMultiple,
        }

    def clean_starts_at(self):
        value = self.cleaned_data['starts_at']
        if not self.instance.pk and value < timezone.now():
            raise forms.ValidationError('The event cannot be started')
        return value

    def clean_max_attendees(self):
        value = self.cleaned_data['max_attendees']
        if self.instance.pk and value < self.instance.bookings.count():
            raise forms.ValidationError('You cannot go below the number of current bookings')
        return value