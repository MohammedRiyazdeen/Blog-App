from rest_framework import serializers
from .models import Post, Comment, Like


class AuthorProfileSerializer(serializers.Serializer):
    """Serializes the minimal author info needed in a post response."""
    id = serializers.IntegerField(source='author.id')
    username = serializers.CharField(source='author.username')
    profile_image = serializers.SerializerMethodField()
    bio = serializers.SerializerMethodField()

    def get_profile_image(self, obj):
        request = self.context.get('request')
        if hasattr(obj.author, 'profile'):
            image = obj.author.profile.profile_image
            if image and request:
                return request.build_absolute_uri(image.url)
        return None

    def get_bio(self, obj):
        if hasattr(obj.author, 'profile'):
            return obj.author.profile.bio or ''
        return ''


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Comment
        # Keep 'user' out; expose as 'author' for consistency
        fields = ['id', 'author', 'content', 'created_at']

    def validate_content(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Comment cannot be empty or too short.")
        return value


class PostSerializer(serializers.ModelSerializer):
    # Nested author profile — resolved from obj directly so context propagates
    author_profile = serializers.SerializerMethodField()
    # Keep flat 'author' and 'author_id' for backward-compat with existing JS
    author = serializers.ReadOnlyField(source='author.username')
    author_id = serializers.ReadOnlyField(source='author.id')
    comments = CommentSerializer(many=True, read_only=True)
    likes_count = serializers.SerializerMethodField()
    user_liked = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'title', 'content',
            'author', 'author_id', 'author_profile',
            'created_at', 'updated_at',
            'likes_count', 'user_liked',
            'comments',
        ]

    # ---- Validation ----

    def validate_title(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Title must be at least 5 characters long.")
        return value

    def validate_content(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Content must be at least 10 characters long.")
        return value

    # ---- SerializerMethodFields ----

    def get_author_profile(self, obj):
        serializer = AuthorProfileSerializer(obj, context=self.context)
        return serializer.data

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_user_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

