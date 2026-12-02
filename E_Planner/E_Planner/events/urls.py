from django.urls import path

from events import views

app_name = 'events'

urlpatterns = [
    path('api/events/', views.EventListAPIView.as_view(), name='api-list'),
    path('api/events/<int:pk>/register/', views.EventBookAPIView.as_view(), name='event-register'),
    path('events/', views.EventListView.as_view(), name='list'),
    path('events/add/', views.EventCreateView.as_view(), name='create'),
    path('events/<int:pk>/', views.EventDetailView.as_view(), name='detail'),
    path('events/<int:pk>/edit/', views.EventUpdateView.as_view(), name='edit'),
    path('events/<int:pk>/delete/', views.EventDeleteView.as_view(), name='delete'),
    path('events/<int:pk>/book/', views.BookEventView.as_view(), name='book'),
    path('events/mine/', views.MyEventView.as_view(), name='my-events'),
]