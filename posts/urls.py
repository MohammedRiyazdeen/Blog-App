from django.urls import path
from .views import PostListCreateView, PostDetailView, CommentListCreateView, LikeAPIView

urlpatterns = [
    path('posts/', PostListCreateView.as_view(), name='post-list'),
    path('posts/<int:pk>/', PostDetailView.as_view(), name='post-detail'),
    path('posts/<int:post_id>/comments/', CommentListCreateView.as_view(), name='post-comments'),
    path('posts/<int:post_id>/like/', LikeAPIView.as_view(), name='post-like'),
]
