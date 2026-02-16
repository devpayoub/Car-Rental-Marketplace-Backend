from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from account.serializers import UserRegistrationSerializer,UserLoginSerializer,UserProfileSerializer,UserChangePasswordSerializer,SendPasswordResetEmailSerializer,UserPasswordResetSerializer
from account.renderers import UserRenderer
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiExample

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class UserRegistrationView(APIView):
  renderer_classes = [UserRenderer]
  
  @extend_schema(
      request=UserRegistrationSerializer,
      responses={201: UserRegistrationSerializer},
      examples=[
          OpenApiExample(
              'User Registration',
              value={
                  "email": "user@example.com",
                  "name": "Jane Doe",
                  "tc": True,
                  "password": "Password123!",
                  "password2": "Password123!"
              },
              request_only=True,
          )
      ]
  )
  def post(self,request,format=None):
    serializer = UserRegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token = get_tokens_for_user(user)
    return Response({'token':token,'msg':'Registration Success'},status=status.HTTP_201_CREATED)


class UserLoginView(APIView):
  renderer_classes = [UserRenderer]

  @extend_schema(
      request=UserLoginSerializer,
      examples=[
          OpenApiExample(
              'User Login',
              value={
                  "email": "user@example.com",
                  "password": "Password123!"
              },
              request_only=True,
          )
      ]
  )
  def post(self, request, format=None):
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.data.get('email')
    password = serializer.data.get('password')
    user = authenticate(email=email, password=password)
    if user is not None:
      token = get_tokens_for_user(user)
      return Response({'token':token,'msg':'Login Success'}, status=status.HTTP_200_OK)
    else:
      return Response({'errors':{'non_field_errors':['Email or Password is not Valid']}}, status=status.HTTP_404_NOT_FOUND)
    

class UserProfileView(APIView):
  renderer_classes = [UserRenderer]
  permission_classes = [IsAuthenticated]
  
  @extend_schema(
      responses={200: UserProfileSerializer}
  )
  def get(self, request, format=None):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)
  
  @extend_schema(
      request=UserProfileSerializer,
      responses={200: UserProfileSerializer}
  )
  def put(self, request, format=None):
    serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
    if serializer.is_valid():
      serializer.save()
      return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
  
class UserChangePasswordView(APIView):
  renderer_classes = [UserRenderer]
  permission_classes = [IsAuthenticated]

  @extend_schema(
      request=UserChangePasswordSerializer,
      examples=[
          OpenApiExample(
              'Change Password',
              value={
                  "password": "NewPassword123!",
                  "password2": "NewPassword123!"
              },
              request_only=True,
          )
      ]
  )
  def post(self, request, format=None):
    serializer = UserChangePasswordSerializer(data=request.data, context={'user':request.user})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Changed Successfully'}, status=status.HTTP_200_OK)

  
class SendPasswordResetEmailView(APIView):
  renderer_classes = [UserRenderer]

  @extend_schema(
      request=SendPasswordResetEmailSerializer,
      examples=[
          OpenApiExample(
              'Send Reset Email',
              value={
                  "email": "user@example.com"
              },
              request_only=True,
          )
      ]
  )
  def post(self, request, format=None):
    serializer = SendPasswordResetEmailSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset link send. Please check your Email'}, status=status.HTTP_200_OK)

class UserPasswordResetView(APIView):
  renderer_classes = [UserRenderer]

  @extend_schema(
      request=UserPasswordResetSerializer,
      examples=[
          OpenApiExample(
              'Confirm Password Reset',
              value={
                  "password": "VeryNewPassword123!",
                  "password2": "VeryNewPassword123!"
              },
              request_only=True,
          )
      ]
  )
  def post(self, request, uid, token, format=None):
    serializer = UserPasswordResetSerializer(data=request.data, context={'uid':uid, 'token':token})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset Successfully'}, status=status.HTTP_200_OK)
