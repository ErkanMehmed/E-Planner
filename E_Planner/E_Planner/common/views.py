from django.shortcuts import render
from django.views.generic import TemplateView
from events.models import Event


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['upcoming_events'] = Event.objects.upcoming().select_related('venue')[:3]
        return context
