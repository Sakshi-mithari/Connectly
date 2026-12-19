from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('follow/<int:user_id>/', views.toggle_follow, name='toggle_follow'),
    path('user/<int:user_id>/', views.profile, name='user_profile'),
    path('notifications/', views.notifications, name='notifications'),
    path('friends/', views.friends_list, name='friends_list'),
]