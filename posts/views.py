from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Post, Like
from .models import Post, Like, Comment, SavedPost
from django.urls import reverse
from .models import Story
from accounts.models import Follow
from django.utils import timezone


@login_required(login_url='login')
def home(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        image = request.FILES.get('image')

        if content or image:
            Post.objects.create(
                author=request.user,
                content=content,
                image=image
            )

        return redirect('home')

    posts = Post.objects.select_related(
        'author'
    ).prefetch_related('likes')

    for post in posts:
        post.is_liked = post.likes.filter(
            user=request.user
        ).exists()

    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('following_id', flat=True)

    stories = Story.objects.filter(
        author_id__in=list(following_ids) + [request.user.id],
        expires_at__gt=timezone.now()
    ).select_related('author')

    return render(request, 'home.html', {
        'posts': posts,
        'stories': stories
    })



@login_required(login_url='login')
def like_post(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)

        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post
        )

        if not created:
            like.delete()

        is_liked = Like.objects.filter(
            user=request.user,
            post=post
        ).exists()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            from django.http import JsonResponse

            return JsonResponse({
                'is_liked': is_liked,
                'total_likes': post.likes.count()
            })

    return redirect('home')



from django.http import JsonResponse


@login_required(login_url='login')
def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)

        content = request.POST.get('comment', '').strip()

        if not content:
            return JsonResponse({
                'success': False,
                'message': 'Comment cannot be empty.'
            }, status=400)

        comment = Comment.objects.create(
            user=request.user,
            post=post,
            content=content
        )

        return JsonResponse({
            'success': True,
            'username': comment.user.username,
            'content': comment.content,
            'created_at': 'just now',
            'delete_url': reverse('delete_comment', args=[comment.id])
       })

    return JsonResponse({
        'success': False,
        'message': 'Invalid request.'
    }, status=400)


@login_required(login_url='login')
def delete_comment(request, comment_id):
    from django.http import JsonResponse

    if request.method == 'POST':
        comment = get_object_or_404(
            Comment,
            id=comment_id,
            user=request.user
        )

        comment.delete()

        return JsonResponse({
            'success': True,
            'message': 'Comment deleted successfully.'
        })

    return JsonResponse({
        'success': False,
        'message': 'Invalid request.'
    }, status=400)
    
@login_required(login_url='login')
def delete_post(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(
            Post,
            id=post_id,
            author=request.user
        )
        post.delete()

    return redirect('home')

@login_required(login_url='login')
def search_users(request):
    query = request.GET.get('q', '')

    users = User.objects.filter(
        username__icontains=query
    ).exclude(
        id=request.user.id
    )

    return render(request, 'search_users.html', {
        'users': users,
        'query': query
    })



@login_required(login_url='login')
def save_post(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)

        saved_post, created = SavedPost.objects.get_or_create(
            user=request.user,
            post=post
        )

        if not created:
            saved_post.delete()

    return redirect('saved_posts')



@login_required(login_url='login')
def saved_posts(request):
    saved_items = SavedPost.objects.filter(
        user=request.user
    ).select_related(
        'post', 'post__author'
    ).prefetch_related('post__likes')

    posts = [item.post for item in saved_items]

    for post in posts:
        post.is_liked = post.likes.filter(
            user=request.user
        ).exists()

    return render(request, 'saved_posts.html', {
        'posts': posts
    })
    
@login_required(login_url='login')
def add_story(request):
    if request.method == 'POST':
        media = request.FILES.get('media')

        if media:
            Story.objects.create(
                author=request.user,
                media=media
            )

            return redirect('home')

    return render(request, 'add_story.html')    


@login_required(login_url='login')
def delete_story(request, story_id):
    if request.method == 'POST':
        Story.objects.filter(
            id=story_id,
            author=request.user
        ).delete()

    return redirect('home')
