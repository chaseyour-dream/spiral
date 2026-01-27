from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import random
import string

class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    def __str__(self):
        return f"OTP for {self.user.username} - {self.otp}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()
    
    @classmethod
    def generate_otp(cls, user):
        # Generate 6-digit OTP
        otp = ''.join(random.choices(string.digits, k=6))
        
        # Set expiration time (10 minutes from now)
        expires_at = timezone.now() + timezone.timedelta(minutes=10)
        
        # Create OTP record
        otp_record = cls.objects.create(
            user=user,
            otp=otp,
            expires_at=expires_at
        )
        
        return otp_record
