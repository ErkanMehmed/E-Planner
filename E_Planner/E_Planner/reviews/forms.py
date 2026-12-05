from django import forms

from reviews.models import Review

RATING_CHOICES = [(value, f'{value} / 5') for value in range(1, 6)]

class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(choices=RATING_CHOICES, coerce=int, widget=forms.RadioSelect, label='Rating', error_messages={'required': 'Please choose a rating'},)

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {'comment': 'Your comment'}
        help_texts = {'comment': 'At least 10 characters, up to 1000'}
        widgets = {'comment': forms.Textarea(attrs={'rows': 5, 'placeholder': 'What do you think...'})}
        error_messages = {'comment': {'required': 'Please write a few words about your experience'}}

    def __init__(self, *args, author=None, event=None, **kwargs):
        super().__init__(*args, **kwargs)
        if author is not None:
            self.instance.author = author
        if event is not None:
            self.instance.event = event

    def clean_comment(self):
        comment = self.cleaned_data['comment'].strip()
        if len(comment) < 10:
            raise forms.ValidationError('Your comment must be at least 10 characters')
        return comment