from django import forms
from django.contrib.auth.forms import UserCreationForm, SetPasswordForm
from django.contrib.auth import get_user_model
from users.models import Pricing, CustomUser, Order, Coupon, Roles, Settings, Channels
from website.models import Testimonials, Results, Faq

class PricingForm(forms.ModelForm):
    class Meta:
        model = Pricing
        fields = ['name', 'channel', 'price', 'per', 'duration', 'date_type','discount']

class PricingEditForm(forms.ModelForm):
    class Meta:
        model = Pricing
        fields = ['name', 'channel', 'price', 'per', 'duration', 'date_type','discount']

class ChannelForm(forms.ModelForm):
    class Meta:
        model = Channels
        fields = ['name', 'description', 'telegram_channel_username', 'telegram_channel_invite_link', 'mt5_login', 'mt5_password', 'mt5_server_name']

class ChannelEditForm(forms.ModelForm):
    class Meta:
        model = Channels
        fields = ['name', 'description', 'telegram_channel_username', 'telegram_channel_invite_link', 'mt5_login', 'mt5_password', 'mt5_server_name']

class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ['service', 'code', 'percentage']

class CouponEditForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ['service', 'code', 'percentage']
        
class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonials
        fields = ['comment', 'user', 'title']

class TestimonialEditForm(forms.ModelForm):
    class Meta:
        model = Testimonials
        fields = ['comment', 'user', 'title']

class ResultForm(forms.ModelForm):
    name = forms.CharField(widget=forms.TextInput(
        attrs={'class': 'form-control', 'id':'exampleInputEmail1', 'placeholder': 'Name'}),
        label="Name*")
    
    image = forms.ImageField(widget=forms.FileInput(
        attrs={'class': 'custom-file-input', 'id':'exampleInputFile'}))
    
    class Meta:
        model = Results
        fields = ['name', 'image']

class ResultEditForm(forms.ModelForm):
    class Meta:
        model = Results
        fields = ['name', 'image']

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['name', 'user', 'total_amt', 'payment_method', 'paid_status', 'transfer_proof']

class OrderEditForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['name', 'user', 'total_amt', 'payment_method', 'transfer_proof']


class FaqForm(forms.ModelForm):
    class Meta:
        model = Faq
        fields = ['question', 'answer']

class FaqEditForm(forms.ModelForm):
    class Meta:
        model = Faq
        fields = ['question', 'answer']

class CustomerForm(UserCreationForm):
    class Meta:
        model = get_user_model()
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']

class CustomerEditForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ['first_name', 'last_name','username', 'email', 'profile_picture']

class RoleForm(forms.ModelForm):
    class Meta:
        model = Roles
        fields = [
            'name', 
            'dashboard_total_users', 'dashboard_total_sales', 'dashboard_total_pending', 'dashboard_total_earning', 
            'results_view', 'results_add', 'results_edit', 'results_delete', 
            'testimonial_view', 'testimonial_add', 'testimonial_edit', 'testimonial_delete',
            'coupon_view', 'coupon_add', 'coupon_edit', 'coupon_delete',
            'pricing_view', 'pricing_add', 'pricing_edit', 'pricing_delete',
            'channel_view', 'channel_add', 'channel_edit', 'channel_delete',
            'order_view', 'order_add', 'order_edit', 'order_delete',
            'subscription_view', 'subscription_edit', 
            'user_view', 'user_add', 'user_edit', 'user_delete',
            'userrole_view', 'userrole_add', 'userrole_edit', 'userrole_delete',
            'faq_view', 'faq_add', 'faq_edit', 'faq_delete',
        ]

class RoleEditForm(forms.ModelForm):
    class Meta:
        model = Roles
        fields = [
            'name', 
            'dashboard_total_users', 'dashboard_total_sales', 'dashboard_total_pending', 'dashboard_total_earning', 
            'results_view', 'results_add', 'results_edit', 'results_delete', 
            'testimonial_view', 'testimonial_add', 'testimonial_edit', 'testimonial_delete',
            'coupon_view', 'coupon_add', 'coupon_edit', 'coupon_delete',
            'pricing_view', 'pricing_add', 'pricing_edit', 'pricing_delete',
            'channel_view', 'channel_add', 'channel_edit', 'channel_delete',
            'order_view', 'order_add', 'order_edit', 'order_delete',
            'subscription_view', 'subscription_edit', 
            'user_view', 'user_add', 'user_edit', 'user_delete',
            'userrole_view', 'userrole_add', 'userrole_edit', 'userrole_delete',
            'faq_view', 'faq_add', 'faq_edit', 'faq_delete',
            ]

class ChangeCustomerPasswordForm(SetPasswordForm):
    class Meta:
        model = get_user_model()
        fields = ['new_password1', 'new_password2']
     
class MTTSetupForm(forms.ModelForm):
    class Meta:
        model = Settings
        fields = ['telegram_api', 'telegram_api_hash', 'telegram_bot_token', 'telegram_username', 'telegram_phone_number']
