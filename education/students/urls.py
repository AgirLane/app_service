from django.urls import path
from . import views


urlpatterns = [
    path('', views.PostListView.as_view(), name='home'),
    path('about/', views.about, name='about'),
    path('hello/<str:name>/', views.hello, name='hello'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/new/', views.post_create, name='post_create'),
    path('category/<int:pk>/', views.CategoryPostListView.as_view(), name='category'),
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('register/', views.register, name='register'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),
    path('profile/<int:pk>', views.ProfileView.as_view(), name='profile'),

]