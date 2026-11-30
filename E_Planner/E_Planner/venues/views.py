from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin
from django.db.models import Q, ProtectedError
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from venues.models import Venue
from venues.forms import VenueForm
from common.mixins import OwnerRequiredMixin


class VenueListView(ListView):
    model = Venue
    paginate_by = 6
    template_name = 'venues/venue_list.html'

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(Q(name__icontains=query) | Q(city__icontains=query))

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context

class VenueDetailView(DetailView):
    model = Venue
    template_name = 'venues/venue_detail.html'
    context_object_name = 'venue'

    def get_queryset(self):
        return super().get_queryset().select_related('created_by')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_owner'] = self.object.created_by_id == self.request.user.is_authenticated
        return context

class VenueCreateView(PermissionRequiredMixin, CreateView):
    model = Venue
    form_class = VenueForm
    template_name = 'venues/venue_create.html'
    permission_required = 'venues.add_venue'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class VenueUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Venue
    form_class = VenueForm
    template_name = 'venues/venue_update.html'
    owner_field = 'created_by'

class VenueDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Venue
    owner_field = 'created_by'
    template_name = 'venues/venue_delete.html'
    success_url = reverse_lazy('venues:list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, 'This venue cannot be deleted.')
            return redirect(self.object)