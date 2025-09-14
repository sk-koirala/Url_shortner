from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models.functions import TruncDate

from .models import ShortURL, Click
from .forms import ShortenForm, PasswordForm
from .utils import unique_code, hash_password, verify_password

from user_agents import parse as parse_ua
import qrcode
from io import BytesIO

def home(request):
    form = ShortenForm()
    recent = ShortURL.objects.filter(is_active=True).order_by('-created_at')[:5]
    return render(request, 'home.html', {'form': form, 'recent': recent})

def create_short(request):
    if request.method != 'POST':
        return redirect('home')

    form = ShortenForm(request.POST)
    if not form.is_valid():
        return render(request, 'home.html', {'form': form})

    original_url = form.cleaned_data['original_url']
    custom_alias = form.cleaned_data['custom_alias'].strip()
    expires_days = form.cleaned_data.get('expires_days')
    password = form.cleaned_data.get('password', '')

    if custom_alias:
        if ShortURL.objects.filter(short_code=custom_alias).exists():
            messages.error(request, "Custom alias already taken. Try another.")
            return render(request, 'home.html', {'form': form})
        code = custom_alias
    else:
        code = unique_code(ShortURL, length=7)

    expires_at = None
    if expires_days:
        expires_at = timezone.now() + timedelta(days=expires_days)

    su = ShortURL.objects.create(
        user=request.user if request.user.is_authenticated else None,
        original_url=original_url,
        short_code=code,
        expires_at=expires_at,
        password_hash=hash_password(password),
    )

    full_short = request.build_absolute_uri('/' + su.short_code)
    return render(request, 'result.html', {'short': su, 'short_url': full_short})

def _client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

def redirect_code(request, code):
    su = get_object_or_404(ShortURL, short_code=code)

    if not su.is_active or su.is_expired():
        messages.error(request, "This link is inactive or expired.")
        return redirect('home')

    session_key = f'link_auth_{su.id}'
    if su.password_hash and not request.session.get(session_key):
        if request.method == 'POST':
            form = PasswordForm(request.POST)
            if form.is_valid() and verify_password(su.password_hash, form.cleaned_data['password']):
                request.session[session_key] = True
            else:
                messages.error(request, "Incorrect password.")
                return render(request, 'password_prompt.html', {'form': form, 'short': su})
        else:
            return render(request, 'password_prompt.html', {'form': PasswordForm(), 'short': su})

    # Log click
    ua = request.META.get('HTTP_USER_AGENT','')
    ref = request.META.get('HTTP_REFERER','')
    ip = _client_ip(request)
    Click.objects.create(short_url=su, ip_address=ip, user_agent=ua, referrer=ref)

    su.clicks = su.clicks + 1
    su.save(update_fields=['clicks'])

    return redirect(su.original_url)

@login_required
def dashboard(request):
    q = ShortURL.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'dashboard.html', {'links': q})

@login_required
def delete_link(request, pk):
    su = get_object_or_404(ShortURL, pk=pk, user=request.user)
    su.delete()
    messages.success(request, "Link deleted.")
    return redirect('dashboard')

@login_required
def toggle_active(request, pk):
    su = get_object_or_404(ShortURL, pk=pk, user=request.user)
    su.is_active = not su.is_active
    su.save(update_fields=['is_active'])
    return redirect('dashboard')

def stats(request, code):
    su = get_object_or_404(ShortURL, short_code=code)

    clicks_by_day = (Click.objects
                     .filter(short_url=su)
                     .annotate(day=TruncDate('timestamp'))
                     .values('day')
                     .annotate(total=Count('id'))
                     .order_by('day'))

    ua_qs = Click.objects.filter(short_url=su).values_list('user_agent', flat=True)
    mobile = desktop = tablet = 0
    for u in ua_qs:
        try:
            ua = parse_ua(u)
            if ua.is_mobile: mobile += 1
            elif ua.is_tablet: tablet += 1
            else: desktop += 1
        except:
            desktop += 1

    context = {
        'short': su,
        'clicks_by_day': list(clicks_by_day),
        'device_counts': {'mobile': mobile, 'tablet': tablet, 'desktop': desktop},
        'full_short': request.build_absolute_uri('/' + su.short_code),
    }
    return render(request, 'stats.html', context)

def qr_png(request, code):
    su = get_object_or_404(ShortURL, short_code=code)
    #url = request.build_absolute_uri('/' + su.short_code)
    #url = f"http://192.168.1.10:8000/{su.short_code}"
    url = su.original_url
    img = qrcode.make(url)
    buf = BytesIO()
    img.save(buf, format='PNG')
    return HttpResponse(buf.getvalue(), content_type='image/png')

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "🎉 Welcome! Your account was created.")
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

# --- Simple JSON API ---
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_shorten(request):
    original = request.data.get('url') or request.POST.get('url')
    custom = request.data.get('alias') or request.POST.get('alias') or ''
    if not original:
        return Response({'error': 'url is required'}, status=400)
    if custom:
        if ShortURL.objects.filter(short_code=custom).exists():
            return Response({'error':'alias already taken'}, status=409)
        code = custom
    else:
        code = unique_code(ShortURL, 7)
    su = ShortURL.objects.create(original_url=original, short_code=code)
    return Response({'short': request.build_absolute_uri('/' + su.short_code)})

@api_view(['GET'])
@permission_classes([AllowAny])
def api_stats(request, code):
    su = get_object_or_404(ShortURL, short_code=code)
    total = su.clicks
    days = (Click.objects
            .filter(short_url=su)
            .annotate(day=TruncDate('timestamp'))
            .values('day')
            .annotate(total=Count('id'))
            .order_by('day'))
    return Response({'short': code, 'original': su.original_url,'clicks': total,'by_day': list(days)})
