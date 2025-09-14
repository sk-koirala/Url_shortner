from django.contrib import admin
from .models import ShortURL, Click

@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = ('short_code','original_url','user','clicks','created_at','expires_at','is_active')
    search_fields = ('short_code','original_url')
    list_filter = ('is_active',)

@admin.register(Click)
class ClickAdmin(admin.ModelAdmin):
    list_display = ('short_url','timestamp','ip_address')
    search_fields = ('short_url__short_code','ip_address','user_agent')
    list_filter = ('timestamp',)
