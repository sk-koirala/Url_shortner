from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

class ShortURL(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    original_url = models.URLField()
    short_code = models.CharField(max_length=16, unique=True, db_index=True)
    clicks = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    password_hash = models.CharField(max_length=128, blank=True)

    def is_expired(self) -> bool:
        return bool(self.expires_at and timezone.now() > self.expires_at)

    def __str__(self):
        return f"{self.short_code} -> {self.original_url}"

class Click(models.Model):
    short_url = models.ForeignKey(ShortURL, on_delete=models.CASCADE, related_name='clicks_log')
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    referrer = models.TextField(blank=True)

    def __str__(self):
        return f"Click({self.short_url.short_code}) @ {self.timestamp}"
