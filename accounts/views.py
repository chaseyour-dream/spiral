from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST
from django.contrib.auth import update_session_auth_hash
from .forms import CustomUserCreationForm, CustomPasswordResetForm, OTPVerificationForm, SetPasswordForm
from .models import PasswordResetOTP

class CustomLoginView(LoginView):
    form_class = AuthenticationForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('core:home')

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created successfully! Please login.')
        return response

class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        # Allow GET requests for logout (less secure but user-friendly)
        if request.method == 'GET':
            return self.post(request, *args, **kwargs)
        messages.info(request, 'You have been logged out successfully.')
        return super().dispatch(request, *args, **kwargs)

# OTP-based Password Reset Views
def otp_password_reset(request):
    if request.method == 'POST':
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.get(email=email)
            
            # Generate and send OTP
            otp_record = PasswordResetOTP.generate_otp(user)
            
            # Send OTP via email
            send_mail(
                subject='Password Reset OTP - Spiral Engineering',
                message=f'''
Hello {user.username},

You requested to reset your password for your Spiral Engineering account.

Your OTP (One-Time Password) is: {otp_record.otp}

This OTP will expire in 10 minutes. Please use it to reset your password.

If you didn't request this password reset, please ignore this email.

Best regards,
Spiral Engineering & Educational Consultancy Pvt. Ltd.
                ''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            # Store user ID in session for OTP verification
            request.session['password_reset_user_id'] = user.id
            request.session['password_reset_email'] = email
            
            messages.success(request, 'OTP has been sent to your email address.')
            return redirect('accounts:otp_verify')
    else:
        form = CustomPasswordResetForm()
    
    return render(request, 'accounts/otp_password_reset.html', {'form': form})

def otp_verify(request):
    user_id = request.session.get('password_reset_user_id')
    email = request.session.get('password_reset_email')
    
    if not user_id:
        return redirect('accounts:otp_password_reset')
    
    user = User.objects.get(id=user_id)
    
    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            
            # Verify OTP
            try:
                otp_record = PasswordResetOTP.objects.get(
                    user=user,
                    otp=otp,
                    is_used=False
                )
                
                if otp_record.is_valid():
                    # Mark OTP as used
                    otp_record.is_used = True
                    otp_record.save()
                    
                    # Store OTP verification in session
                    request.session['otp_verified'] = True
                    messages.success(request, 'OTP verified successfully. Please set your new password.')
                    return redirect('accounts:set_password')
                else:
                    form.add_error('otp', 'OTP has expired. Please request a new one.')
            except PasswordResetOTP.DoesNotExist:
                form.add_error('otp', 'Invalid OTP. Please try again.')
    else:
        form = OTPVerificationForm()
    
    return render(request, 'accounts/otp_verify.html', {
        'form': form,
        'email': email
    })

def set_password(request):
    if not request.session.get('otp_verified') or not request.session.get('password_reset_user_id'):
        return redirect('accounts:otp_password_reset')
    
    user_id = request.session.get('password_reset_user_id')
    user = User.objects.get(id=user_id)
    
    if request.method == 'POST':
        form = SetPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password1']
            user.set_password(new_password)
            user.save()
            
            # Clear session
            del request.session['password_reset_user_id']
            del request.session['password_reset_email']
            del request.session['otp_verified']
            
            messages.success(request, 'Your password has been reset successfully. Please login with your new password.')
            return redirect('accounts:login')
    else:
        form = SetPasswordForm()
    
    return render(request, 'accounts/set_password.html', {'form': form})

def resend_otp(request):
    user_id = request.session.get('password_reset_user_id')
    email = request.session.get('password_reset_email')
    
    if not user_id:
        return redirect('accounts:otp_password_reset')
    
    user = User.objects.get(id=user_id)
    
    # Generate new OTP
    otp_record = PasswordResetOTP.generate_otp(user)
    
    # Send OTP via email
    send_mail(
        subject='Password Reset OTP (Resend) - Spiral Engineering',
        message=f'''
Hello {user.username},

You requested to resend the OTP for your password reset.

Your new OTP (One-Time Password) is: {otp_record.otp}

This OTP will expire in 10 minutes.

Best regards,
Spiral Engineering & Educational Consultancy Pvt. Ltd.
        ''',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )
    
    messages.success(request, 'New OTP has been sent to your email address.')
    return redirect('accounts:otp_verify')

# Keep the old views for backward compatibility
class CustomPasswordResetView(PasswordResetView):
    form_class = CustomPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'
