from django import forms

from venues.models import Venue


class VenueForm(forms.ModelForm):
    class Meta:
        model = Venue
        exclude = ['created_by', 'created_at']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Venue Name'}),
            'description': forms.Textarea(attrs={'placeholder': 'Description'}),
            'address': forms.TextInput(attrs={'placeholder': 'Address'}),
            'city': forms.TextInput(attrs={'placeholder': 'City'}),
            'capacity': forms.NumberInput(attrs={'placeholder': 'Capacity'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            added_by = self.instance.created_by
            self.fields['added_by'] = forms.CharField(label='Added by', disabled=True, required=False, initial=added_by.username if added_by else '-',)
