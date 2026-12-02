from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from rest_framework import permissions, status
from rest_framework.generics import ListAPIView
from events.serializers import EventSerializer
from events.models import Event, NotBookable, Category
from rest_framework.response import Response
from rest_framework.views import APIView
from registrations.models import Booking
from common.mixins import OwnerRequiredMixin
from events.forms import EventForm



class IsAttendee(permissions.BasePermission):
    message = 'Only attendee can attend event'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.groups.filter(name="Attendees").exists()

class EventListAPIView(ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return (Event.objects.upcoming().select_related('venue', 'organizer').prefetch_related('categories').annotate(guest_count=Count('attendees')))

class EventBookAPIView(APIView):
    permission_classes = [IsAttendee]

    def post(self, request, pk):
        with transaction.atomic():
            event = get_object_or_404(Event.objects.upcoming().select_for_update(), pk=pk)
            if event.bookings.filter(guest=request.user).exists():
                return Response({'detail': 'You are already booked'}, status=status.HTTP_200_OK)
            if event.bookings.count() >= event.max_attendees:
                return Response ({'detail': 'This event is full'}, status=status.HTTP_409_CONFLICT)
            booking, created = Booking.objects.get_or_create(event=event, guest=request.user)
        if not created:
            return Response({'detail': 'You are already booked'}, status=status.HTTP_200_OK)
        return Response({'detail': 'Booked'}, status=status.HTTP_201_CREATED)


class EventListView(ListView):
    model = Event
    paginate_by = 6
    SORTS = {'date': 'starts_at', '-date': '-starts_at', 'title': 'title'}

    def get_queryset(self):
        queryset = (Event.objects.upcoming().select_related('venue', 'organizer').prefetch_related('categories').annotate(guest_count=Count('attendees', distinct=True)))
        query = self.request.GET.get('q', "").strip()
        categories = self.request.GET.get('categories', "")
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(venue__city__icontains=query))
        if categories.isdigit():
            queryset = queryset.filter(categories__id=categories)
        return queryset.order_by(self.SORTS.get(self.request.GET.get('sort'), 'starts_at'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

class EventDetailView(DetailView):
    model = Event

    def get_queryset(self):
        return (super().get_queryset().select_related('venue', 'organizer').prefetch_related('categories').annotate(guest_count=Count('attendees', distinct=True)))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['is_owner'] = user.is_authenticated and self.object.organizer_id == user.id
        context['is_booked'] = user.is_authenticated and self.object.bookings.filter(guest=user).exists()
        context['spots_left'] = max(self.object.max_attendees - self.object.guest_count, 0)
        return context

class EventCreateView(PermissionRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    permission_required = 'events.add_event'

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        return super().form_valid(form)

class EventUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    owner_field = 'organizer'

class EventDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Event
    owner_field = 'organizer'
    success_url = reverse_lazy('events:list')

class BookEventView(LoginRequiredMixin, UserPassesTestMixin, View):
    http_method_names = ['post']

    def test_func(self):
        return self.request.user.groups.filter(name="Attendees").exists()

    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        try:
            created = event.book(request.user)
        except NotBookable as error:
            messages.error(request, str(error))
        else:
            messages.success(request, 'You are booked') if created else messages.info(request, 'You are already booked')
        return redirect(event)

class MyEventView(LoginRequiredMixin, ListView):
    template_name = 'events/my_events.html'

    def get_queryset(self):
        return self.request.user.organized_events.select_related('venue').order_by('-starts_at')