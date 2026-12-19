from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('<int:user_id>/', views.chat_home, name='chat_with_user'),
    path('send/<int:user_id>/', views.send_message, name='send_message'),
]