
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('like/<int:post_id>/', views.like_post, name='like_post'),
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('comment/delete/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    path('post/delete/<int:post_id>/', views.delete_post, name='delete_post'),
    path('search/', views.search_users, name='search_users'),
    path('post/save/<int:post_id>/', views.save_post, name='save_post'),
    path('saved-posts/', views.saved_posts, name='saved_posts'),
    path('story/add/', views.add_story, name='add_story'),
    path('story/<int:story_id>/delete/', views.delete_story, name='delete_story'),

]