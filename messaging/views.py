from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Message, Conversation, ChatMessage
from .forms import MessageForm, ChatMessageForm

ALLOWED_USER_TYPES = {'buyer', 'mechanic', 'seller', 'spare_parts_vendor'}

@login_required(login_url='accounts:login')
def inbox(request):
    user_messages = Message.objects.filter(receiver=request.user)
    paginator = Paginator(user_messages, 20)
    page_number = request.GET.get('page')
    user_messages = paginator.get_page(page_number)
    
    context = {
        'messages': user_messages,
    }
    return render(request, 'messaging/inbox.html', context)


@login_required(login_url='accounts:login')
def send_message(request, user_id=None):
    if user_id:
        receiver = get_object_or_404(User, pk=user_id)
    else:
        receiver = None
    
    if request.method == 'POST':
        receiver_id = request.POST.get('receiver')
        receiver = get_object_or_404(User, pk=receiver_id)
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = receiver
            message.save()
            messages.success(request, f'Message sent to {receiver.get_full_name() or receiver.username}!')
            return redirect('messaging:inbox')
    else:
        form = MessageForm()
    
    # Get all users except the current user
    users = User.objects.filter(profile__user_type__in=ALLOWED_USER_TYPES).exclude(pk=request.user.pk)
    
    context = {
        'form': form,
        'receiver': receiver,
        'users': users,
    }
    return render(request, 'messaging/send_message.html', context)


@login_required(login_url='accounts:login')
def message_detail(request, pk):
    message = get_object_or_404(Message, pk=pk)
    
    if message.receiver != request.user:
        messages.error(request, 'You do not have permission to view this message.')
        return redirect('messaging:inbox')
    
    if not message.read:
        message.read = True
        message.save()
    
    context = {
        'message': message,
    }
    return render(request, 'messaging/message_detail.html', context)


@login_required(login_url='accounts:login')
def delete_message(request, pk):
    message = get_object_or_404(Message, pk=pk)
    
    if message.receiver != request.user:
        messages.error(request, 'You do not have permission to delete this message.')
        return redirect('messaging:inbox')
    
    if request.method == 'POST':
        message.delete()
        messages.success(request, 'Message deleted successfully!')
        return redirect('messaging:inbox')
    
    return render(request, 'messaging/delete_message.html', {'message': message})


@login_required(login_url='accounts:login')
def chat_list(request):
    conversations = request.user.conversations.all().prefetch_related('participants', 'messages')
    paginator = Paginator(conversations, 20)
    page_number = request.GET.get('page')
    conversations = paginator.get_page(page_number)
    
    context = {
        'conversations': conversations,
    }
    return render(request, 'messaging/chat_list.html', context)


@login_required(login_url='accounts:login')
def start_chat(request, user_id):
    other_user = get_object_or_404(User, pk=user_id)
    
    if request.user == other_user:
        messages.error(request, 'You cannot start a chat with yourself.')
        return redirect('messaging:chat_list')

    # Ensure only the defined user roles can chat.
    if not hasattr(request.user, 'profile') or request.user.profile.user_type not in ALLOWED_USER_TYPES:
        messages.error(request, 'Your account is not allowed to start chats.')
        return redirect('messaging:chat_list')
    if not hasattr(other_user, 'profile') or other_user.profile.user_type not in ALLOWED_USER_TYPES:
        messages.error(request, 'This user is not allowed to receive chats.')
        return redirect('messaging:chat_list')
    
    # Find or create conversation
    conversation = (
        Conversation.objects.filter(participants=request.user)
        .filter(participants=other_user)
        .distinct()
        .first()
    )
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, other_user)
    
    return redirect('messaging:chat_detail', pk=conversation.pk)


@login_required(login_url='accounts:login')
def chat_detail(request, pk):
    conversation = get_object_or_404(Conversation, pk=pk)
    
    if request.user not in conversation.participants.all():
        messages.error(request, 'You do not have permission to view this conversation.')
        return redirect('messaging:chat_list')
    
    chat_messages = conversation.messages.all()
    
    if request.method == 'POST':
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            chat_message = form.save(commit=False)
            chat_message.conversation = conversation
            chat_message.sender = request.user
            chat_message.save()
            conversation.save()  # Update the updated_at timestamp
            return redirect('messaging:chat_detail', pk=conversation.pk)
    else:
        form = ChatMessageForm()
    
    context = {
        'conversation': conversation,
        'messages': chat_messages,
        'form': form,
    }
    return render(request, 'messaging/chat_detail.html', context)
