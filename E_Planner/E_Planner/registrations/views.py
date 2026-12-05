from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, DeleteView
from registrations.models import Booking
from common.mixins import OwnerRequiredMixin
from events.models import Event


class MyBookingView(LoginRequiredMixin, ListView):
    template_name = 'registrations/my_booking.html'
    paginate_by = 6

    def get_queryset(self):
        queryset = Booking.objects.filter(guest=self.request.user).select_related('event', 'event__venue')
        now = timezone.now()
        if self.request.GET.get('when') == 'past':
            return queryset.filter(event__starts_at__lt=now).order_by('-event__starts_at')
        return queryset.filter(event__starts_at__gte=now).order_by('event__starts_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['when'] = 'past' if self.request.GET.get('when') == 'past' else 'upcoming'
        return context

class CancelBookingView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Booking
    owner_field = 'guest'
    template_name = 'registrations/cancel_booking.html'
    success_url = reverse_lazy('registrations:my-bookings')

    def form_valid(self, form):
        if self.object.event.starts_at <= timezone.now():
            messages.error(self.request, 'You cannot cancel this booking that has already started')
            return redirect(self.success_url)
        messages.success(self.request, 'Your booking was cancelled')
        return super().form_valid(form)

class EventGuestsView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    template_name = 'registrations/event_guests.html'
    paginate_by = 20

    def get_event(self):
        if not hasattr(self, '_event'):
            self._event = get_object_or_404(Event, pk=self.kwargs['pk'])
        return self._event

    def test_func(self):
        return self.get_event().organizer_id == self.request.user.id

    def get_queryset(self):
        return self.get_event().bookings.select_related('guest').order_by('booked_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event'] = self.get_event()
        return context
