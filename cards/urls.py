from django.urls import path
from . import views

app_name = 'cards'

urlpatterns = [
    path('', views.card_list, name='list'),
    path('cards/<str:card_id>/', views.card_detail, name='detail'),
    path('cards/<str:card_id>/edit/', views.card_edit, name='edit'),
    path('cards/<str:card_id>/history/', views.card_history, name='history'),
    path('cards/<str:card_id>/link/add/', views.add_link, name='add_link'),
    path('links/<int:link_id>/remove/', views.remove_link, name='remove_link'),
    path('api/cards/', views.api_cards, name='api_cards'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
