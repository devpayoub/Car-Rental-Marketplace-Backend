from django.urls import path,include
from account.views import UserRegistrationView,UserLoginView,UserProfileView,UserChangePasswordView,SendPasswordResetEmailView,UserPasswordResetView
from account.admin_views import ApproveAgencyView, RejectAgencyView

urlpatterns = [
    path('register/',UserRegistrationView.as_view(),name="register"),
    path('login/',UserLoginView.as_view(),name="login"),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('changepassword/', UserChangePasswordView.as_view(), name='changepassword'),
    path('send-reset-password-email/', SendPasswordResetEmailView.as_view(), name='send-reset-password-email'),
    path('reset-password/<uid>/<token>/', UserPasswordResetView.as_view(), name='reset-password'),
    # Admin endpoints
    path('admin/agencies/<int:id>/approve/', ApproveAgencyView.as_view(), name='approve-agency'),
    path('admin/agencies/<int:id>/reject/', RejectAgencyView.as_view(), name='reject-agency'),
]
