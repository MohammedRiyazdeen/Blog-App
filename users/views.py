from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.contrib.auth import authenticate
from .models import Profile
from .serializers import UserSerializer, ProfileSerializer


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "user": serializer.data,
                "token": token.key
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({'error': 'Please provide both username and password'},
                            status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)

        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "token": token.key,
                "user_id": user.pk,
                "username": user.username,
                "email": user.email
            }, status=status.HTTP_200_OK)

        return Response({'error': 'Invalid credentials'},
                        status=status.HTTP_401_UNAUTHORIZED)


class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def _get_profile(self, user):
        """Safely fetch or create profile for the given user."""
        profile, _ = Profile.objects.get_or_create(user=user)
        return profile

    def get(self, request):
        """Return the authenticated user's profile."""
        profile = self._get_profile(request.user)
        serializer = ProfileSerializer(profile, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        """Update the authenticated user's profile (bio and/or image)."""
        profile = self._get_profile(request.user)
        serializer = ProfileSerializer(
            profile,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --- STANDARD DJANGO VIEWS ---

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError

def register_user(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('home')
    else:
        form = UserCreationForm()
    
    return render(request, 'register.html', {'form': form})

@login_required
def view_profile(request):
    # Fetch user's posts
    posts = request.user.posts.all().order_by('-created_at')
    
    context = {
        'profile': request.user.profile,
        'posts': posts,
        'total_posts': posts.count(),
    }
    return render(request, 'profile.html', context)

@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        bio = request.POST.get('bio', '')
        image = request.FILES.get('profile_image')
        
        # Validation
        if len(bio) > 500:
            messages.error(request, "Bio cannot exceed 500 characters.")
        else:
            profile.bio = bio
            if image:
                if image.size > 5 * 1024 * 1024:
                    messages.error(request, "Image file too large (max 5MB).")
                elif not image.content_type.startswith('image/'):
                    messages.error(request, "Only image files are allowed.")
                else:
                    profile.profile_image = image
            
            profile.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile-page')
            
    return render(request, 'edit_profile.html', {'profile': profile})

