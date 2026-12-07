import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from .forms import PricingForm, PricingEditForm, TestimonialForm, TestimonialEditForm, ResultForm, ResultEditForm, FaqEditForm, FaqForm, CustomerForm, CustomerEditForm, RoleForm, RoleEditForm, ChangeCustomerPasswordForm, OrderForm, OrderEditForm, CouponForm, CouponEditForm, ChannelForm, ChannelEditForm
from website.models import Testimonials,Results, Faq
from django.contrib.auth.decorators import login_required
from users.models import Subscription, CustomUser, Pricing, Order, Coupon, Roles, Channels
from .external_connections import check_telegram_channel, check_mt5_connection, get_date_range, get_mt5_report, get_mt5_report, publish_to_channel, add_user_to_channel
from dateutil.relativedelta import relativedelta
from django.utils import timezone
from datetime import datetime
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.utils import IntegrityError
import pandas as pd

# Create your views here.
@login_required
def dashboard(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.dashboard == True:
        user = request.user.id
        custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
        dark_mode = custom_instance.dark_mode
        orders = Order.objects.all()[:10]
        approved_orders = Order.objects.filter(paid_status="approved")
        users = CustomUser.objects.all()[:10]
        total = 0
        total_pending = Order.objects.filter(paid_status="pending")
        for order in approved_orders:
            total += order.total_amt

        return render(request, 'dashboard/index.html', {'dark_mode':dark_mode, 'orders':orders, 'users':users, 'total':round(total, 2), 'total_pending':total_pending})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('home')

@login_required
def dark_mode(request, mode_option):
    referring_url = request.META.get('HTTP_REFERER')
    user = request.user
    mode = CustomUser.objects.get(id=user.id)
    mode.dark_mode = mode_option
    mode.save()
    if referring_url:
        return HttpResponseRedirect(referring_url)
    else:
        return HttpResponseRedirect(dashboard)

#Pricing
@login_required
def pricing(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.pricing_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Pricing.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(name__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            prices = paginator.page(page_number)
        except PageNotAnInteger:
            prices = paginator.page(1)
        except EmptyPage:
            prices = paginator.page(paginator.num_pages)

        return render(request, 'pricing/index.html', {'prices':prices, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_pricing(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.pricing_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            pricing_form = PricingForm(request.POST, request.FILES)

            if pricing_form.is_valid():
                pricing_form.save()
                return redirect('pricing')
        else:
            pricing_form = PricingForm()

        return render(request, 'pricing/add_pricing.html', {'pricing_form': pricing_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('pricing')

@login_required
def edit_pricing(request, pricing_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.pricing_edit == True:
        dark_mode = custom_instance.dark_mode
        pricing = get_object_or_404(Pricing, id=pricing_id)
        if request.method == 'POST':
            form = PricingEditForm(request.POST, instance=pricing)
            if form.is_valid():
                form.save()
                messages.success(request, "Pricing edited successfully!")
                return redirect('pricing')  # Replace 'book_list' with your URL name
        else:
            form = PricingEditForm(instance=pricing)
        return render(request, 'pricing/edit_pricing.html', {'form': form, 'pricing':pricing,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('pricing')

@login_required
def delete_pricing(request, pricing_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.pricing_delete == True:
        pricing = get_object_or_404(Pricing, id=pricing_id)
        pricing.delete()
        messages.success(request, "Pricing deleted successfully!")
        return redirect("pricing")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('pricing')


#Coupons
@login_required
def coupon(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.coupon_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Coupon.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(user__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            coupons = paginator.page(page_number)
        except PageNotAnInteger:
            coupons = paginator.page(1)
        except EmptyPage:
            coupons = paginator.page(paginator.num_pages)

        return render(request, 'coupon/index.html', {'coupons':coupons, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_coupon(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.coupon_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            coupon_form = CouponForm(request.POST, request.FILES)

            if coupon_form.is_valid():
                coupon_form.save()
                return redirect('coupon')
        else:
            coupon_form = CouponForm()

        return render(request, 'coupon/add_coupon.html', {'coupon_form': coupon_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('coupon')

@login_required                                     
def edit_coupon(request, coupon_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.coupon_edit == True:
        dark_mode = custom_instance.dark_mode
        coupon = get_object_or_404(Coupon, id=coupon_id)
        if request.method == 'POST':
            form = CouponEditForm(request.POST, instance=coupon)
            if form.is_valid():
                form.save()
                messages.success(request, "coupon edited successfully!")
                return redirect('coupon')  # Replace 'book_list' with your URL name
        else:
            form = CouponEditForm(instance=coupon)
        return render(request, 'coupon/edit_coupon.html', {'form': form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('coupon')

@login_required
def delete_coupon(request, coupon_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.coupon_delete == True:
        coupon = get_object_or_404(Coupon, id=coupon_id)
        coupon.delete()
        messages.success(request, "coupon deleted successfully!")
        return redirect("coupon")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('coupon')
    
#Testimonials
@login_required
def testimonial(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.testimonial_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Testimonials.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(user__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            testimonials = paginator.page(page_number)
        except PageNotAnInteger:
            testimonials = paginator.page(1)
        except EmptyPage:
            testimonials = paginator.page(paginator.num_pages)

        return render(request, 'testimonial/index.html', {'testimonials':testimonials, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_testimonial(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.testimonial_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            testimonial_form = TestimonialForm(request.POST, request.FILES)

            if testimonial_form.is_valid():
                testimonial_form.save()
                return redirect('testimonial')
        else:
            testimonial_form = TestimonialForm()

        return render(request, 'testimonial/add_testimonial.html', {'testimonial_form': testimonial_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('testimonial')

@login_required                                      
def edit_testimonial(request, testimonial_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.testimonial_edit == True:
        dark_mode = custom_instance.dark_mode
        testimonial = get_object_or_404(Testimonials, id=testimonial_id)
        if request.method == 'POST':
            form = TestimonialEditForm(request.POST, instance=testimonial)
            if form.is_valid():
                form.save()
                messages.success(request, "testimonial edited successfully!")
                return redirect('testimonial')  # Replace 'book_list' with your URL name
        else:
            form = TestimonialEditForm(instance=testimonial)
        return render(request, 'testimonial/edit_testimonial.html', {'form': form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('testimonial')

@login_required
def delete_testimonial(request, testimonial_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.testimonial_delete == True:
        testimonial = get_object_or_404(Testimonials, id=testimonial_id)
        testimonial.delete()
        messages.success(request, "testimonial deleted successfully!")
        return redirect("testimonial")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('testimonial')
     
#Results
@login_required
def result(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.results_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Results.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(name__icontains=search_query) |
                Q(image__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            results = paginator.page(page_number)
        except PageNotAnInteger:
            results = paginator.page(1)
        except EmptyPage:
            results = paginator.page(paginator.num_pages)

        return render(request, 'result/index.html', {'results':results, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_result(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.results_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            result_form = ResultForm(request.POST, request.FILES)

            if result_form.is_valid():
                result_form.save()
                return redirect('result')
        else:
            result_form = ResultForm()

        return render(request, 'result/add_result.html', {'result_form': result_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('result')

@login_required                                                
def edit_result(request, result_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.results_edit == True:
        dark_mode = custom_instance.dark_mode
        result = get_object_or_404(Results, id=result_id)
        if request.method == 'POST':
            form = ResultEditForm(request.POST, request.FILES, instance=result)
            if form.is_valid():
                form.save()
                messages.success(request, "result edited successfully!")
                return redirect('result')  # Replace 'book_list' with your URL name
        else:
            form = ResultEditForm(instance=result)
        return render(request, 'result/edit_result.html', {'form': form, 'result':result,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('result')

@login_required
def delete_result(request, result_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.results_delete == True:
        result = get_object_or_404(Results, id=result_id)
        result.delete()
        messages.success(request, "result deleted successfully!")
        return redirect("result")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('result')

#orders
@login_required
def order(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.order_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Order.objects.all().order_by('-id')  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(name__icontains=search_query) |
                Q(image__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            orders = paginator.page(page_number)
        except PageNotAnInteger:
            orders = paginator.page(1)
        except EmptyPage:
            orders = paginator.page(paginator.num_pages)

        return render(request, 'order/index.html', {'orders':orders, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_order(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.order_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            order_form = OrderForm(request.POST, request.FILES)

            if order_form.is_valid():
                paid_status = order_form.cleaned_data['paid_status']
                pricing_id = order_form.cleaned_data['name']
                user_id = order_form.cleaned_data['user']
                order_form.save()
                if paid_status == 'approved':
                    add_subscription(request, pricing_id.duration, pricing_id.date_type, user_id.id)
                return redirect('order')
        else:
            order_form = OrderForm()

        return render(request, 'order/add_order.html', {'order_form': order_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('order')

@login_required                                                
def edit_order(request, order_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.order_edit == True:
        dark_mode = custom_instance.dark_mode
        order = get_object_or_404(Order, id=order_id)
        if request.method == 'POST':
            form = OrderEditForm(request.POST, request.FILES, instance=order)
            if form.is_valid():
                form.save()
                messages.success(request, "order edited successfully!")
                return redirect('order')  # Replace 'book_list' with your URL name
        else:
            form = OrderEditForm(instance=order)
        return render(request, 'order/edit_order.html', {'form': form, 'order':order,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('order')
    
@login_required
def change_order_status(request, order_id, status):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.order_edit == True:
        order = get_object_or_404(Order, id=order_id)
        if status == "cancelled":
            order.paid_status = "cancelled"
            order.save()
        if status == "pending":
            order.paid_status = "pending"
            order.save()
        if status == "approved":
            add_subscription(request, order.name.duration, order.name.date_type, order.user.id, order.name.channel)
            order.paid_status = "approved"
            order.save()
        messages.success(request, "order deleted successfully!")
        return redirect("order")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('order')

@login_required
def delete_order(request, order_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.order_delete == True:
        order = get_object_or_404(Order, id=order_id)
        order.delete()
        messages.success(request, "order deleted successfully!")
        return redirect("order")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

#channels
@login_required
def channel(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.channel_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Channels.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(user__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            channels = paginator.page(page_number)
        except PageNotAnInteger:
            channels = paginator.page(1)
        except EmptyPage:
            channels = paginator.page(paginator.num_pages)

        return render(request, 'channels/index.html', {'channels':channels, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_channel(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.channel_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            channel_form = ChannelForm(request.POST, request.FILES)

            if channel_form.is_valid():
                channel_form.save()
                return redirect('channel')
        else:
            channel_form = ChannelForm()

        return render(request, 'channels/add_channel.html', {'channel_form': channel_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('channel')

@login_required                                     
def edit_channel(request, channel_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.channel_edit == True:
        dark_mode = custom_instance.dark_mode
        channel = get_object_or_404(Channels, id=channel_id)
        if request.method == 'POST':
            form = ChannelEditForm(request.POST, instance=channel)
            if form.is_valid():
                form.save()
                messages.success(request, "channel edited successfully!")
                return redirect('channel')  # Replace 'book_list' with your URL name
        else:
            form = ChannelEditForm(instance=channel)
        return render(request, 'channels/edit_channel.html', {'form': form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('channel')

@login_required
def delete_channel(request, channel_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.channel_delete == True:
        channel = get_object_or_404(Channels, id=channel_id)
        channel.delete()
        messages.success(request, "channel deleted successfully!")
        return redirect("channel")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('channel')


#FAQ
@login_required
def faq(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.faq_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Faq.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(question__icontains=search_query) |
                Q(answer__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            faqs = paginator.page(page_number)
        except PageNotAnInteger:
            faqs = paginator.page(1)
        except EmptyPage:
            faqs = paginator.page(paginator.num_pages)

        return render(request, 'faq/index.html', {'faqs':faqs, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_faq(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.faq_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            faq_form = FaqForm(request.POST, request.FILES)

            if faq_form.is_valid():
                faq_form.save()
                return redirect('faq')
        else:
            faq_form = FaqForm()

        return render(request, 'faq/add_faq.html', {'faq_form': faq_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('faq')

@login_required                             
def edit_faq(request, faq_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.faq_edit == True:
        dark_mode = custom_instance.dark_mode
        faq = get_object_or_404(Faq, id=faq_id)
        if request.method == 'POST':
            form = FaqEditForm(request.POST, instance=faq)
            if form.is_valid():
                form.save()
                messages.success(request, "faq edited successfully!")
                return redirect('faq')  # Replace 'book_list' with your URL name
        else:
            form = FaqEditForm(instance=faq)
        return render(request, 'faq/edit_faq.html', {'form': form, 'faq':faq,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('faq')

@login_required
def delete_faq(request, faq_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.faq_delete == True:
        faq = get_object_or_404(Faq, id=faq_id)
        faq.delete()
        messages.success(request, "faq deleted successfully!")
        return redirect("faq")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('faq')
    

#customer
@login_required
def customer(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.user_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = CustomUser.objects.all()  # Replace with your data query
        if request.method == 'POST' and request.FILES['file']:
            # Get the uploaded file
            file = request.FILES['file']

            # Read Excel file into a pandas DataFrame
            df = pd.read_excel(file)

            # Iterate over DataFrame rows
            for index, row in df.iterrows():
                # Extract data from the row
                sn = row['S/N']
                username_value = row['NAME']
                date_value = row['DATE']

                # Convert date string to datetime object if needed
                # Example: date_value = pd.to_datetime(date_value)
                print("{} - {} - {}".format(sn, username_value, date_value))
                # Create and save Django model object
                user = CustomUser(username=username_value, expiring_on=date_value)
                user.save()
                messages.success(request, "Database Updated!")

        if search_query:
            data = data.filter(
                Q(question__icontains=search_query) |
                Q(answer__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            customers = paginator.page(page_number)
        except PageNotAnInteger:
            customers = paginator.page(1)
        except EmptyPage:
            customers = paginator.page(paginator.num_pages)

        return render(request, 'customer/index.html', {'customers':customers, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_customer(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.user_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            customer_form = CustomerForm(request.POST, request.FILES)

            if customer_form.is_valid():
                
                user = customer_form.save()
                subscription = Subscription(user = user)
                subscription.save()
                return redirect('customer')
        else:
            customer_form = CustomerForm()

        return render(request, 'customer/add_customer.html', {'customer_form': customer_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('customer')

@login_required                           
def edit_customer(request, customer_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.user_edit == True:
        dark_mode = custom_instance.dark_mode
        customer = get_object_or_404(CustomUser, id=customer_id)
        if request.method == 'POST':
            form = CustomerEditForm(request.POST, instance=customer)
            if form.is_valid():
                form.save()
                messages.success(request, "customer edited successfully!")
                return redirect('customer')  # Replace 'book_list' with your URL name
        else:
            form = CustomerEditForm(instance=customer)
        return render(request, 'customer/edit_customer.html', {'form': form, 'customer':customer,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('customer')

@login_required
def delete_customer(request, customer_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.user_delete == True:
        customer = get_object_or_404(CustomUser, id=customer_id)
        customer_sub = get_object_or_404(Subscription, user=customer.id)
        customer_sub.delete()
        customer.delete()
        messages.success(request, "customer deleted successfully!")
        return redirect("customer")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('customer')

@login_required
def change_customer_password(request, customer_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.user_edit == True:
        dark_mode = custom_instance.dark_mode
        customer = get_object_or_404(CustomUser, id=customer_id)
        if request.method == 'POST':
            form = ChangeCustomerPasswordForm(customer, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "User's password has been changed")
                return redirect('customer')
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)
        
        user = request.user
        sub = Subscription.objects.get(user=user)
        form = ChangeCustomerPasswordForm(customer)
        return render(request, 'customer/change_password.html', {'form': form, 'sub':sub, 'user':user, 'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('customer')

#Roles and Permissions
@login_required
def role(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.userrole_view == True:
        dark_mode = custom_instance.dark_mode
        search_query = request.GET.get('q')
        data = Roles.objects.all()  # Replace with your data query

        if search_query:
            data = data.filter(
                Q(question__icontains=search_query) |
                Q(answer__icontains=search_query)
                # Add more fields as needed
            )

        paginator = Paginator(data, 10)  # 10 items per page
        page_number = request.GET.get('page')

        try:
            roles = paginator.page(page_number)
        except PageNotAnInteger:
            roles = paginator.page(1)
        except EmptyPage:
            roles = paginator.page(paginator.num_pages)

        return render(request, 'role/index.html', {'roles':roles, 'search_query':search_query,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_role(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.userrole_add == True:
        dark_mode = custom_instance.dark_mode
        if request.method == 'POST':
            role_form = RoleForm(request.POST, request.FILES)

            if role_form.is_valid():
                role_form.save()
                return redirect('role')
        else:
            role_form = RoleForm()

        return render(request, 'role/add_role.html', {'role_form': role_form,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('role')

@login_required                             
def edit_role(request, role_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.userrole_edit == True:
        dark_mode = custom_instance.dark_mode
        role = get_object_or_404(Roles, id=role_id)
        if request.method == 'POST':
            form = RoleEditForm(request.POST, instance=role)
            if form.is_valid():
                form.save()
                messages.success(request, "role edited successfully!")
                return redirect('role')  # Replace 'book_list' with your URL name
        else:
            form = RoleEditForm(instance=role)
        return render(request, 'role/edit_role.html', {'form': form, 'role':role,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('role')

@login_required
def delete_role(request, role_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.userrole_delete == True:
        role = get_object_or_404(Roles, id=role_id)
        role.delete()
        messages.success(request, "role deleted successfully!")
        return redirect("role")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('role')

@login_required
def mt5_to_telegram(request, channel_id):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.channel_edit == True:
        user = request.user.id
        custom_instance = CustomUser.objects.get(id=user)
        dark_mode = custom_instance.dark_mode
        generated_text = ""
        channel = Channels.objects.filter(id=channel_id).first()
        telegram_connection_result = False
        telegram_response_message = ""
        current_datetime = datetime.now()
        telegram_connection_result, telegram_response_message = check_telegram_channel(channel.telegram_channel_username)
        mt5_connection_result, mt5_response_message = check_mt5_connection(channel.mt5_server_name, channel.mt5_login, channel.mt5_password)
        date_type=""
        try:
            button_name = request.GET['button_name']
        except KeyError:
            button_name = "button not found in GET parameters"
            print(button_name)
        if 'generate_daily_results' in request.POST:
            current_datetime = datetime.now()
            date_type = "DAILY"  # Or "DAILY", "MONTHLY"
            start_date, end_date = get_date_range(date_type, current_datetime)
            generated_text, total_pips, red_pips, net_pips= get_mt5_report(start_date, end_date, channel.mt5_server_name, channel.mt5_login, channel.mt5_password)
            return render(request, 'mt5_to_telegram/index.html', {'dark_mode':dark_mode, 'generated_text': generated_text, 'total_pips':round(total_pips,2), 'red_pips':round(red_pips,2), 'net_pips':round(red_pips,2), 'channel':channel, 'mt5_connection_result':mt5_connection_result, 'mt5_response_message':mt5_response_message, 'button_name':date_type})
        elif 'generate_weekly_results' in request.POST:
            current_datetime = datetime.now()
            date_type = "WEEKLY"  # Or "WEEKLY", "MONTHLY"
            start_date, end_date = get_date_range(date_type, current_datetime)
            generated_text, total_pips, red_pips, net_pips= get_mt5_report(start_date, end_date, channel.mt5_server_name, channel.mt5_login, channel.mt5_password)
            return render(request, 'mt5_to_telegram/index.html', {'dark_mode':dark_mode, 'generated_text': generated_text, 'total_pips':round(total_pips,2), 'red_pips':round(red_pips,2), 'net_pips':round(red_pips,2), 'channel':channel, 'mt5_connection_result':mt5_connection_result, 'mt5_response_message':mt5_response_message, 'button_name':date_type})
        elif 'generate_monthly_results' in request.POST:
            current_datetime = datetime.now()
            date_type = "MONTHLY"  # Or "WEEKLY", "MONTHLY"
            start_date, end_date = get_date_range(date_type, current_datetime)
            generated_text, total_pips, red_pips, net_pips= get_mt5_report(start_date, end_date, channel.mt5_server_name, channel.mt5_login, channel.mt5_password)
            return render(request, 'mt5_to_telegram/index.html', {'dark_mode':dark_mode, 'generated_text': generated_text, 'total_pips':round(total_pips,2), 'red_pips':round(red_pips,2), 'net_pips':round(red_pips,2), 'channel':channel, 'mt5_connection_result':mt5_connection_result, 'mt5_response_message':mt5_response_message, 'button_name':date_type})
        if button_name == 'publish':
            try:
                table_data = json.loads(request.GET['table_data'])
                first_table_data = json.loads(request.GET['first_table_data'])
                last_table_data = json.loads(request.GET['last_table_data'])
                report_text = request.GET['report_text']
                last_report_text = request.GET['last_report_text']
                publish_to_channel(table_data, first_table_data, last_table_data, report_text, last_report_text, channel.telegram_channel_username)
                return HttpResponse("Report Published Successfully")
            except KeyError:
                pass
        return render(request, 'mt5_to_telegram/index.html', {'dark_mode':dark_mode, 'generated_text': generated_text, 'channel':channel, 'telegram_connection_result':telegram_connection_result, 'telegram_response_message':telegram_response_message, 'mt5_connection_result':mt5_connection_result, 'mt5_response_message':mt5_response_message, 'button_name':date_type})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def subscription(request):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.subscription_view == True:
        dark_mode = custom_instance.dark_mode
        customers = Subscription.objects.all()
        user = request.user
        try:
            sub = Subscription.objects.filter(user = user, is_active = True)
        except Subscription.DoesNotExist:
            sub = None

        
        sub_type = "month"
        sub_time = 1
        if sub_type == "month":
            additional_time = relativedelta(months=sub_time)
        elif sub_type == "year":
            additional_time = relativedelta(months=sub_time)


        if request.method == 'POST':
            remaining_sub = Subscription.objects.get(user = user)
            current_date = timezone.now()
            remaining_sub.subscribed_on = current_date
            if remaining_sub.expiring_on is not None:
                if timezone.now() <= remaining_sub.expiring_on:
                    remaining_sub.expiring_on += additional_time
                else:
                    remaining_sub.expiring_on = current_date + additional_time
                remaining_sub.is_active = True
                remaining_sub.save()
            else:
                remaining_sub.expiring_on = current_date + additional_time
                remaining_sub.is_active = True
                remaining_sub.save()
                
            print("Request was made successfully!")
            return redirect("subscription")
        return render(request, 'subscription/index.html', {'sub':sub, 'customers':customers,'dark_mode':dark_mode})
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

def add_to_all(request, sub_time, sub_type):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)  # Customize this query as needed
    if custom_instance.role.subscription_view == True:
        subscribers = Subscription.objects.all()
        for sub in subscribers:
            add_subscription(request, sub_time, sub_type, sub.user.id, sub.channel.id)
        return redirect("subscription")
    else:
        messages.warning(request, "Sorry you don't have access to this page!")
        return redirect('dashboard')

@login_required
def add_subscription(request, sub_time, sub_type, user_id, channel):
    user = request.user.id
    custom_instance = CustomUser.objects.get(id=user)
    dark_mode = custom_instance.dark_mode
    
    if sub_type == "day":
        additional_time = relativedelta(days=sub_time)
    elif sub_type == "month":
        additional_time = relativedelta(months=sub_time)
    elif sub_type == "year":
        additional_time = relativedelta(years=sub_time)

    current_date = timezone.now()
    
    try:
        remaining_sub, created = Subscription.objects.get_or_create(
            user_id=user_id,
            channel=channel,
            defaults={'subscribed_on': current_date, 'expiring_on': current_date + additional_time, 'is_active': True}
        )
        
        if not created:
            remaining_sub.subscribed_on = current_date
            if remaining_sub.expiring_on:
                if current_date <= remaining_sub.expiring_on:
                    remaining_sub.expiring_on += additional_time
                else:
                    remaining_sub.expiring_on = current_date + additional_time
            else:
                remaining_sub.expiring_on = current_date + additional_time
            
            invite_link = add_user_to_channel(remaining_sub.channel.telegram_channel_username, remaining_sub.channel.name, remaining_sub.user.username)
            request.session['invite_link'] = invite_link
            remaining_sub.is_active = True
            remaining_sub.save()
        
        print("Request was made successfully! {}, {}".format(user, remaining_sub))

    except IntegrityError:
        print("A subscription with this user and channel already exists.")

    referring_url = request.META.get('HTTP_REFERER')
    if referring_url:
        return HttpResponseRedirect(referring_url)
    else:
        return HttpResponseRedirect('dashboard')