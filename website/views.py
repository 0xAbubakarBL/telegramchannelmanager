import uuid
from django.shortcuts import render,redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from users.models import Pricing, Coupon, Order, CustomUser, Channels
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CouponForm, TransferProofForm
from urllib.parse import urlparse
from .models import *
from dashboard.views import add_subscription
from .services.nowpayments import NOWPaymentsService
from urllib.parse import urlparse, parse_qs
import secrets
import stripe

# Create your views here.
def home(request):
    channels = Channels.objects.filter(education=False)
    educations = Channels.objects.filter(education=True)
    testimonials = Testimonials.objects.all()
    faq = Faq.objects.all()
    results = Results.objects.all().order_by('-id')[:4]
    
    return render(request, 'home/index.html', {'educations':educations, 'testimonials':testimonials, 'faq':faq, 'results':results, 'channels':channels})

def results(request):
    results = Results.objects.all().order_by('-id')
    return render(request, 'results/index.html', {'results':results})

# Checkout
@login_required
def checkout(request, price_id):
    pricing = Pricing.objects.get(id=price_id)
    discount_code_form = CouponForm(request.POST or None)
    order_total = pricing.price_percentage
    discount_code_text = ""
    discount_amount = 0
    discount_percentage = 0
    discount_id = 0

    if request.method == 'POST':
        if discount_code_form.is_valid():
            code = discount_code_form.cleaned_data['code']
            try:
                discount = Coupon.objects.get(code__icontains=code, service=price_id)
                discount_percentage = discount.percentage
                discount_id = discount.id
                discount_amount = (discount.percentage / 100) * pricing.price_percentage
                order_total = pricing.price_percentage - discount_amount
                discount_code_text = discount.code
                messages.success(request, 'Promo Code Applied.')
            except Coupon.DoesNotExist:
                messages.warning(request, 'Invalid Promo Code.')

    return render(request, 'checkout/index.html', {
        'pricing': pricing,
        'order_total': order_total,
        'discount_code_form': discount_code_form,
        'discount_code_text': discount_code_text,
        'discount_amount': discount_amount,
        'discount_percentage': discount_percentage,
        'discount_id': discount_id,
    })
    
def westernunion_transfer(request, price_id, discount_id):
    user=request.user
    pricing = Pricing.objects.get(id = price_id)
    if discount_id > 0:
        discount = Coupon.objects.get(id=discount_id)
        discount_amount = (discount.percentage / 100) * pricing.price_percentage
        order_total = pricing.price_percentage - discount_amount
    else:
        order_total = pricing.price_percentage
    amount = order_total
    if request.method == 'POST':
        form = TransferProofForm(request.POST, request.FILES)
        if form.is_valid():
            transfer_proof = form.cleaned_data['transfer_proof']
            order = Order.objects.create(
                name=pricing,
                channel_name=pricing.channel.name,
                user=user,
                total_amt=amount,
                payment_method="WESTERN UNION TRANSFER",
                transfer_proof=transfer_proof
            )
            messages.success(request, "Payment Proof Submitted Successfully!")
            return redirect('home')
    else:
        form = TransferProofForm()
    return render(request, 'checkout/westernunion_transfer.html',{'form': form, 'amount':amount, 'pricing':pricing})

def skrill_transfer(request, price_id, discount_id):
    user=request.user
    pricing = Pricing.objects.get(id = price_id)
    if discount_id > 0:
        discount = Coupon.objects.get(id=discount_id)
        discount_amount = (discount.percentage / 100) * pricing.price_percentage
        order_total = pricing.price_percentage - discount_amount
    else:
        order_total = pricing.price_percentage
    amount = order_total
    if request.method == 'POST':
        form = TransferProofForm(request.POST, request.FILES)
        if form.is_valid():
            transfer_proof = form.cleaned_data['transfer_proof']
            order = Order.objects.create(
                name=pricing,
                channel_name=pricing.channel.name,
                user=user,
                total_amt=amount,
                payment_method="SKRILL TRANSFER",
                transfer_proof=transfer_proof
            )
            messages.success(request, "Payment Proof Submitted Successfully!")
            return redirect('home')
    else:
        form = TransferProofForm()
    return render(request, 'checkout/skrill_transfer.html',{'form': form, 'amount':amount, 'pricing':pricing})

@login_required
def charge_nowpayments(request, price_id, discount_id):
    user = request.user.id
    payment_method = 'stripe'
    current_url = request.build_absolute_uri()
    parsed_url = urlparse(current_url)
    website_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
    print(website_url)
    pricing = Pricing.objects.get(id = price_id)
    if discount_id > 0:
        discount = Coupon.objects.get(id=discount_id)
        discount_amount = (discount.percentage / 100) * pricing.price_percentage
        order_total = pricing.price_percentage - discount_amount
    else:
        order_total = pricing.price_percentage
    amount = order_total
    # Generate a session token and store it in the session
    session_token = unique_token = secrets.token_hex(32)
    request.session['nowpayments_token'] = session_token
    request.session['source'] = 'nowpayments'

    success_url = '{}/order_processing/{}/{}/{}'.format(website_url,price_id, user, order_total )
    error_url = '{}/payment_error'.format(website_url)
    nowpayments_service = NOWPaymentsService()
    payment_response = nowpayments_service.create_payment(amount, "usd", pricing.channel.name, pricing.name, success_url, error_url, website_url)
    invoice_url = payment_response['invoice_url']
    if invoice_url:
        return redirect(invoice_url)
    else:
        message = payment_response.get('message', 'An error occurred')
        return HttpResponse(message)

@login_required
def charge_stripe(request, price_id, discount_id):
    if not settings.STRIPE_SECRET_KEY:
        raise ImproperlyConfigured("Set STRIPE_SECRET_KEY before enabling Stripe payments.")
    stripe.api_key = settings.STRIPE_SECRET_KEY
    user = request.user.id
    payment_method = 'stripe'
    current_url = request.build_absolute_uri()
    parsed_url = urlparse(current_url)
    website_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
    print(website_url)
    pricing = Pricing.objects.get(id = price_id)
    if discount_id > 0:
        discount = Coupon.objects.get(id=discount_id)
        discount_amount = (discount.percentage / 100) * pricing.price_percentage
        order_total = pricing.price_percentage - discount_amount
    else:
        order_total = pricing.price_percentage
    amount = int(order_total * 100)  # $10.00 in cents
    # Generate a session token and store it in the session
    session_token = unique_token = secrets.token_hex(32)
    request.session['stripe_token'] = session_token
    request.session['source'] = 'stripe'
    # Create a Stripe Checkout session
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[
            {
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': "{} - {}".format(pricing.channel.name, pricing.name),
                        'description': pricing.per  # Replace with your product name
                    },
                    'unit_amount': amount,
                },
                'quantity': 1,
            },
        ],
        mode='payment',
        success_url='{}/order_processing/{}/{}/{}'.format(website_url,price_id, user, order_total ),  # Replace with your success URL
        cancel_url='{}/payment_error'.format(website_url),    # Replace with your cancel URL
    )

    return redirect(session.url)

@login_required
def order_processing(request, price_id, user_id, order_total):
    order_total = float(order_total)
    status = 'approved'
    # Check if the 'source' query parameter is 'stripe'
    source = request.session.get('source', None)
    print(source)
    if source != 'stripe' and source != 'nowpayments':
        messages.warning(request, 'Access Denied. You must be redirected from Payment gateway.')
        return HttpResponseRedirect("/")
    
    # Check for the presence of a session token
    nowpayments_token = request.session.get('nowpayments_token', None)
    stripe_token = request.session.get('stripe_token', None)
    print(nowpayments_token)
    print(stripe_token)
    if not stripe_token and not nowpayments_token:
        messages.warning(request, 'Access Denied. Invalid session token.')
        return HttpResponseRedirect("/")
    
    if 'source' in request.session:
        del request.session['source']
    if 'stripe_token' in request.session:
        del request.session['stripe_token']
    if 'nowpayments_token' in request.session:
        del request.session['nowpayments_token']

    invitation_link = request.session.get('invitation_link', None)
    user = CustomUser.objects.get(id = user_id)
    pricing = Pricing.objects.get(id=price_id)
    add_order_general(request, pricing, user, order_total, source, status)
    return render(request, 'order/success.html', {'invitation_link':invitation_link})
  
def add_order_general(request, pricing_id, user_id, total_amount, method, status):
    order = Order(name = pricing_id, user = user_id, total_amt = total_amount, payment_method = method, paid_status = status, channel_name=pricing_id.channel.name)
    order.save()
    add_subscription(request, pricing_id.duration, pricing_id.date_type, user_id.id, pricing_id.channel)
    return HttpResponse(status = 200)

@login_required
def payment_error(request):
    return render(request, 'order/error.html')