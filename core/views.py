from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView
from django.http import JsonResponse
from .models import *
from .serializers import *

#AppUser
class CreateAppUserView(generics.CreateAPIView):
    queryset = AppUserModel.objects.all()
    serializer_class = AppUserSerializer
    permission_classes = [AllowAny] 
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'register'

class LoginView(TokenObtainPairView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

def health_check(request):
    """Simple health check endpoint for Docker/Dokploy liveness checks."""
    return JsonResponse({"status": "ok"})
