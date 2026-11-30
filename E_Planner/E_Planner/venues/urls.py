from django.urls import path
from venues import views

app_name = 'venues'

urlpatterns = [
    path('', views.VenueListView.as_view(), name='list'),
    path('add/', views.VenueCreateView.as_view(), name='create'),
    path('detail/<int:pk>/', views.VenueDetailView.as_view(), name='detail'),
    path('edit/<int:pk>/', views.VenueUpdateView.as_view(), name='edit'),
    path('delete/<int:pk>/', views.VenueDeleteView.as_view(), name='delete'),

]