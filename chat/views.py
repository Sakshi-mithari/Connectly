
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from .models import Message


@login_required(login_url='login')
def chat_home(request, user_id=None):

    # Show all users except the logged-in user
    users = User.objects.exclude(
        id=request.user.id
    ).annotate(
        unread_count=Count(
            'sent_messages',
            filter=Q(
                sent_messages__receiver=request.user,
                sent_messages__is_read=False
            )
        )
    )

    selected_user = None
    messages = []

    if user_id:
        selected_user = get_object_or_404(User, id=user_id)

        # Get messages between the two users
        messages = Message.objects.filter(
            Q(sender=request.user, receiver=selected_user) |
            Q(sender=selected_user, receiver=request.user)
        ).order_by('created_at')

        # Mark received messages as read
        Message.objects.filter(
            sender=selected_user,
            receiver=request.user,
            is_read=False
        ).update(is_read=True)

    return render(request, 'chat.html', {
        'users': users,
        'selected_user': selected_user,
        'messages': messages
    })


@login_required(login_url='login')
def send_message(request, user_id):

    if request.method == 'POST':
        receiver = get_object_or_404(User, id=user_id)

        content = request.POST.get('content', '').strip()

        if content and receiver != request.user:
            Message.objects.create(
                sender=request.user,
                receiver=receiver,
                content=content
            )

    return redirect('chat_with_user', user_id=user_id)
