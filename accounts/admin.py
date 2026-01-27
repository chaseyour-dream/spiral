from django.contrib import admin
from .models import PasswordResetOTP

# PasswordResetOTP model is not registered with admin to keep it hidden from admin panel
# The model will still function normally and store data in the database
# Only use Django shell or direct database access to manage OTP records
