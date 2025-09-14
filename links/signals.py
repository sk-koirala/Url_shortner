from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.contrib import messages
from django.dispatch import receiver

@receiver(user_logged_in)
def display_login_message(sender, request, user, **kwargs):
    # welcome message on successful login
    messages.success(request, f"👋 Welcome back, {user.username}!")

@receiver(user_logged_out)
def display_logout_message(sender, request, user, **kwargs):
    # message on logout
    messages.info(request, "🚪 You have been logged out.")
