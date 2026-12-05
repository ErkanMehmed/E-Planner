from django.urls import path
from registrations import views

app_name = 'registrations'
urlpatterns = [
    path('my/', views.MyBookingView.as_view(), name='my-bookings'),
    path('<int:pk>/cancel/', views.CancelBookingView.as_view(), name='cancel'),
    path('event/<int:pk>/guests/', views.EventGuestsView.as_view(), name='guests'),
]