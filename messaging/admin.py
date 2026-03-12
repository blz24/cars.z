from django.contrib import admin
from .models import Message, Conversation, ChatMessage


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'subject', 'read', 'created_at')
    list_filter = ('read', 'created_at')
    search_fields = ('sender__username', 'receiver__username', 'subject')
    readonly_fields = ('created_at',)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'sender', 'message', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('sender__username', 'message')
    readonly_fields = ('created_at',)
