from django.urls import path
from . import views

app_name = 'mechanics'

urlpatterns = [
    path('', views.mechanic_list, name='mechanic_list'),
    path('mechanic/<int:pk>/', views.mechanic_detail, name='mechanic_detail'),
    path('add/', views.add_mechanic, name='add_mechanic'),
    path('edit/', views.edit_mechanic, name='mechanic_edit'),
]
