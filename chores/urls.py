from django.urls import path

from . import views

app_name = 'chores'

urlpatterns = [
    path('', views.chore_list, name='list'),
    path('add/', views.chore_create, name='create'),
    path('<int:pk>/complete/', views.chore_complete, name='complete'),
]
