from django.urls import path
from .views import (
    CustomLoginView,
    SignUpView,
    CustomLogoutView,
    CustomPasswordResetView,
    CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView,
    CustomPasswordResetCompleteView,
    otp_password_reset,
    otp_verify,
    set_password,
    resend_otp
)

app_name = 'accounts'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('signup/', SignUpView.as_view(), name='signup'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    
    # OTP-based Password Reset URLs
    path('password-reset/', otp_password_reset, name='otp_password_reset'),
    path('verify-otp/', otp_verify, name='otp_verify'),
    path('set-password/', set_password, name='set_password'),
    path('resend-otp/', resend_otp, name='resend_otp'),
    
    # Traditional Password Reset URLs (kept for backward compatibility)
    path('password_reset/', CustomPasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
