from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('create/', views.create_short, name='create_short'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('delete/<int:pk>/', views.delete_link, name='delete_link'),
    path('toggle/<int:pk>/', views.toggle_active, name='toggle_active'),
    path('stats/<str:code>/', views.stats, name='stats'),
    path('qr/<str:code>.png', views.qr_png, name='qr_png'),
    path('signup/', views.signup, name='signup'),

    # API
    path('api/shorten', views.api_shorten, name='api_shorten'),
    path('api/stats/<str:code>', views.api_stats, name='api_stats'),

    # Redirect route must be last
    path('<str:code>/', views.redirect_code, name='redirect_code'),
]
