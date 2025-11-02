from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from .models import Post, Comment, Like
from .serializers import PostSerializer, CommentSerializer
from .permissions import IsAuthorOrReadOnly


class PostPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class PostListCreateView(generics.ListCreateAPIView):
    queryset = Post.objects.select_related(
        'author', 'author__profile'
    ).prefetch_related(
        'comments__user', 'likes'
    ).order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = PostPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['author']
    search_fields = ['title', 'content']
    ordering_fields = ['created_at', 'updated_at']

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.select_related(
        'author', 'author__profile'
    ).prefetch_related(
        'comments__user', 'likes'
    )
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(
            post_id=self.kwargs['post_id']
        ).select_related('user', 'user__profile').order_by('-created_at')

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        serializer.save(user=self.request.user, post=post)

class LikeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        like = Like.objects.filter(user=request.user, post=post).first()
        
        if like:
            like.delete()
            return Response({"status": "unliked", "message": "Like removed successfully."}, status=status.HTTP_200_OK)
        else:
            Like.objects.create(user=request.user, post=post)
            return Response({"status": "liked", "message": "Post liked successfully."}, status=status.HTTP_201_CREATED)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Post, Comment

from django.db.models import Q

def home_view(request):
    query = request.GET.get('search', '')
    post_list = Post.objects.select_related('author', 'author__profile').prefetch_related('likes', 'comments').order_by('-created_at')
    
    if query:
        post_list = post_list.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )
        
    paginator = Paginator(post_list, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'index.html', {'page_obj': page_obj})

def post_detail_view(request, id):
    post = get_object_or_404(Post.objects.select_related('author', 'author__profile').prefetch_related('likes'), id=id)
    comments = post.comments.select_related('user', 'user__profile').order_by('-created_at')
    
    # Check if user liked the post
    user_has_liked = False
    if request.user.is_authenticated:
        user_has_liked = post.likes.filter(user=request.user).exists()
    
    # Handle Comment Submission
    if request.method == 'POST' and request.user.is_authenticated:
        content = request.POST.get('content', '').strip()
        if len(content) < 2:
            messages.error(request, "Comment cannot be empty or too short.")
        else:
            Comment.objects.create(post=post, user=request.user, content=content)
            messages.success(request, "Comment added successfully.")
            return redirect('post-detail-page', id=post.id)
            
    context = {
        'post': post,
        'comments': comments,
        'user_has_liked': user_has_liked,
    }
    return render(request, 'post_detail.html', context)

@login_required
def create_post_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        
        if len(title) < 5:
            messages.error(request, "Title must be at least 5 characters long.")
        elif len(content) < 10:
            messages.error(request, "Content must be at least 10 characters long.")
        else:
            post = Post.objects.create(title=title, content=content, author=request.user)
            messages.success(request, "Post created successfully.")
            return redirect('post-detail-page', id=post.id)
            
    return render(request, 'create_post.html')

@login_required
def delete_post_view(request, id):
    post = get_object_or_404(Post, id=id)
    
    # Ensure only the author can delete
    if post.author != request.user:
        messages.error(request, "You are not authorized to delete this post.")
        return redirect('post-detail-page', id=post.id)
        
    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully.")
        return redirect('home')
        
    return redirect('post-detail-page', id=post.id)
