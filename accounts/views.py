from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .forms import RegisterForm
from .models import CustomUser, OTPVerification
from .services import send_otp_code
from orders.models import Order


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = False
            user.save()
            otp = OTPVerification.generate_for_user(user)
            sent = send_otp_code(user, otp)
            request.session['pending_verify_user_id'] = user.id
            if sent:
                messages.success(request, f"6 xonali kod {user.email} manziliga yuborildi!")
            else:
                messages.info(request, f"Demo OTP kodingiz: {otp.code}")
            return redirect('accounts:verify_otp')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def verify_otp_view(request):
    user_id = request.session.get('pending_verify_user_id')
    if not user_id:
        return redirect('accounts:login')
    user = get_object_or_404(CustomUser, id=user_id)
    latest_otp = user.otps.filter(is_used=False).order_by('-created_at').first()

    if request.method == 'POST':
        entered_code = request.POST.get('code', '').strip()
        if latest_otp and latest_otp.is_valid() and latest_otp.code == entered_code:
            latest_otp.is_used = True
            latest_otp.save()
            user.is_verified = True
            user.save()
            del request.session['pending_verify_user_id']
            login(request, user)
            messages.success(request, "Hisobingiz muvaffaqiyatli tasdiqlandi!")
            return redirect('store:home')
        messages.error(request, "Kod noto'g'ri yoki muddati tugagan!")

    demo_hint = latest_otp.code if ('console' in settings.EMAIL_BACKEND and latest_otp) else None
    return render(request, 'accounts/verify_otp.html', {'verify_user': user, 'demo_hint': demo_hint})


def login_view(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user:
            login(request, user)
            messages.success(request, f"Xush kelibsiz, {user.username}!")
            return redirect('store:home')
        messages.error(request, "Login yoki parol xato!")
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('store:home')


@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/profile.html', {'orders': orders})
