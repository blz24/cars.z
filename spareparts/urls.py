from django.urls import path
from . import views

app_name = 'spareparts'

urlpatterns = [
    path('', views.spare_parts_list, name='spare_parts_list'),
    path('part/<int:pk>/', views.spare_parts_detail, name='spare_parts_detail'),
    path('add/', views.add_spare_part, name='add_spare_part'),
    path('edit/<int:pk>/', views.edit_spare_part, name='edit_spare_part'),
    path('delete/<int:pk>/', views.delete_spare_part, name='delete_spare_part'),
    path('shops/', views.shop_list, name='shop_list'),
    path('shop/<int:pk>/', views.shop_detail, name='shop_detail'),
    path('manage-shop/', views.manage_shop, name='manage_shop'),
    path('my-parts/', views.my_spare_parts, name='my_spare_parts'),
]
