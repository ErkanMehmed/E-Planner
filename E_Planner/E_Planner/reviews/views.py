from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from events.models import Event
from reviews.models import Review
from reviews.forms import ReviewForm
from common.mixins import OwnerRequiredMixin


class EventReviewsView(ListView):
    template_name = 'reviews/event_reviews.html'
    paginate_by = 5

    def get_event(self):
        if not hasattr(self, '_event'):
            self._event = get_object_or_404(Event, pk=self.kwargs['event_pk'])
        return self._event

    def get_queryset(self):
        return self.get_event().reviews.select_related('author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        event = self.get_event()
        user = self.request.user
        context['event'] = event
        context['stats'] = event.reviews.aggregate(average=Avg('rating'), total=Count('id'))
        context['can_review'] = event.can_be_reviewed_by(user)
        context['my_review'] = (event.reviews.filter(author=user).first() if user.is_authenticated else None)
        return context

class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'

    def get_event(self):
        if not hasattr(self, '_event'):
            self._event = get_object_or_404(Event, pk=self.kwargs['event_pk'])
        return self._event

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['author'] = self.request.user
        kwargs['event'] = self.get_event()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event'] = self.get_event()
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Thanks your review was published')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('reviews:event-reviews', kwargs={'event_pk': self.get_event().pk})

class ReviewUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    owner_field = 'author'
    template_name = 'reviews/review_form.html'

    def get_queryset(self):
        return super().get_queryset().select_related('event')

    def get_success_url(self):
        return reverse('reviews:event-reviews', kwargs={'event_pk': self.object.event_id})

class ReviewDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Review
    owner_field = 'author'
    template_name = 'reviews/review_delete.html'

    def get_success_url(self):
        return reverse('reviews:event-reviews', kwargs={'event_pk': self.object.event_id})
