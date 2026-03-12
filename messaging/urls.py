from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('send/', views.send_message, name='send_message'),
    path('send/<int:user_id>/', views.send_message, name='send_message_to_user'),
    path('message/<int:pk>/', views.message_detail, name='message_detail'),
    path('message/<int:pk>/delete/', views.delete_message, name='delete_message'),
    path('chats/', views.chat_list, name='chat_list'),
    path('chat/start/<int:user_id>/', views.start_chat, name='start_chat'),
    path('chat/<int:pk>/', views.chat_detail, name='chat_detail'),
]
