from logging.config import valid_ident
from typing import Protocol
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db.models.query_utils import Q

from .forms import UserRegistrationForm, UserLoginForm, UserUpdateForm, SetPasswordForm, PasswordResetForm, ChangeTelegramUsernameForm
from .decorators import user_not_authenticated
from .tokens import account_activation_token
from .models import Subscription, Order, Pricing, Channels
from dateutil.relativedelta import relativedelta
from django.utils import timezone

@login_required
def my_account(request):
    user =request.user
    sub = Subscription.objects.filter(user=user)
    return render(request=request,template_name="users/my_account.html", context={'sub':sub})

def signup_redirect(request):
    messages.error(request, "Something wrong here, it may be that you already have account!")
    return redirect("home")

@login_required
def custom_logout(request):
    logout(request)
    messages.info(request, "Logged out successfully!")
    return redirect("home")

@login_required
def profile(request, username):
    if request.method == "POST":
        user = request.user
        form = UserUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            user_form = form.save()
            messages.success(request, f'{user_form.username}, Your profile has been updated!')
            return redirect("profile", user_form.username)

        for error in list(form.errors.values()):
            messages.error(request, error)

    user = get_user_model().objects.filter(username=username).first()
    try:
        sub = Subscription.objects.filter(user = user)
    except Subscription.DoesNotExist:
        sub = None
    if user:
        form = UserUpdateForm(instance=user)
        form.fields['bio'].widget.attrs = {'rows': 1}
        return render(
            request=request,
            template_name="users/profile.html",
            context={"form": form, "sub":sub}
            )
    
    return redirect("home")

@login_required
def my_orders(request):
    user = request.user
    sub = Subscription.objects.filter(user=user)
    orders = Order.objects.filter(user = user)
    return render(
        request=request, 
        template_name="users/my_orders.html",
        context={'sub':sub,'orders':orders}
        )

@login_required
def my_subscription(request):
    user = request.user
    sub = Subscription.objects.filter(user=user)
    pricing = Pricing.objects.all()
    channels = Channels.objects.all()
    return render(
        request=request, 
        template_name="users/subscription.html",
        context={'sub':sub, 'pricing':pricing, 'channels':channels}
        )