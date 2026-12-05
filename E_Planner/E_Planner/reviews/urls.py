from django.urls import path
from reviews import views

app_name = 'reviews'
urlpatterns = [
    path('events/<int:event_pk>/', views.EventReviewsView.as_view(), name='event-reviews'),
    path('events/<int:event_pk>/add/', views.ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/edit/', views.ReviewUpdateView.as_view(), name='review-edit'),
    path('<int:pk>/delete/', views.ReviewDeleteView.as_view(), name='review-delete'),

]