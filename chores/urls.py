from django.urls import path

from . import views

app_name = 'chores'

urlpatterns = [
    path('', views.chore_list, name='list'),
    path('add/', views.chore_create, name='create'),
    path('<int:pk>/complete/', views.chore_complete, name='complete'),
    path('setup/', views.household_setup, name='setup'),
    path('invite/', views.invite_create, name='invite'),
    path('invite/<uuid:token>/', views.invitation_accept, name='invite_accept'),
    path('rotate/', views.rotate_chore_assignments, name='rotate'),
    path('progress/', views.progress, name='progress'),
    path('signup/', views.signup, name='signup'),
    path('google-login/', views.google_login, name='google_login'),
]
