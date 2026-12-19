
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from .models import Profile, Follow, Notification
from posts.models import Post
from .models import Follow


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, 'Registration successful!')
        return redirect('login')

    return render(request, 'register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def profile(request, user_id=None):
    if user_id:
        profile_user = get_object_or_404(User, id=user_id)
    else:
        profile_user = request.user

    user_profile, created = Profile.objects.get_or_create(
        user=profile_user
    )

    user_posts = Post.objects.filter(
        author=profile_user
    ).order_by('-created_at')

    is_own_profile = profile_user == request.user

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    return render(request, 'profile.html', {
        'profile': user_profile,
        'user_posts': user_posts,
        'profile_user': profile_user,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_own_profile': is_own_profile
    })


@login_required(login_url='login')
def edit_profile(request):
    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        request.user.first_name = request.POST.get(
            'full_name', ''
        ).strip()

        request.user.email = request.POST.get(
            'email', ''
        ).strip()

        user_profile.bio = request.POST.get(
            'bio', ''
        ).strip()

        if request.FILES.get('profile_picture'):
            user_profile.profile_picture = request.FILES[
                'profile_picture'
            ]

        request.user.save()
        user_profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    return render(request, 'edit_profile.html', {
        'profile': user_profile
    })


@login_required(login_url='login')
def toggle_follow(request, user_id):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Invalid request.'
        }, status=400)

    target_user = get_object_or_404(User, id=user_id)

    if target_user == request.user:
        return JsonResponse({
            'success': False,
            'message': 'You cannot follow yourself.'
        }, status=400)

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target_user
    )

    if not created:
     follow.delete()
    else:
     Notification.objects.create(
        recipient=target_user,
        sender=request.user,
        message="started following you"
    )    

    return JsonResponse({
        'success': True,
        'is_following': created,
        'followers_count': Follow.objects.filter(
            following=target_user
        ).count()
    })
    
    
@login_required(login_url='login')
def notifications(request):
    user_notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    # Mark all notifications as read
    user_notifications.filter(is_read=False).update(is_read=True)

    return render(request, 'notifications.html', {
        'notifications': user_notifications
    })
    
@login_required(login_url='login')
def friends_list(request):
    friends = Follow.objects.filter(
        follower=request.user
    ).select_related('following', 'following__profile')

    return render(request, 'friends.html', {
        'friends': friends
    })    