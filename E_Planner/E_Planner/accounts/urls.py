from django.contrib.auth.views import LogoutView
from django.urls import path
from accounts import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/<int:pk>/', views.UserDetailView.as_view(), name='profile'),
    path('profile/<int:pk>/edit/', views.UserProfileUpdateView.as_view(), name='profile-edit'),
    path('delete-profile/', views.UserProfileDeleteView.as_view(), name='profile-delete'),
]