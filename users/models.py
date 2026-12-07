from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.core.files.storage import default_storage
from django.contrib.auth import get_user_model
from datetime import datetime, timezone
import os


class Roles(models.Model):
    name = models.CharField(max_length=150)
    dashboard = models.BooleanField(default=False)
    dashboard_total_users = models.BooleanField(default=False)
    dashboard_total_sales = models.BooleanField(default=False)
    dashboard_total_pending = models.BooleanField(default=False)
    dashboard_total_earning = models.BooleanField(default=False)
    results_view = models.BooleanField(default=False)
    results_add = models.BooleanField(default=False)
    results_edit = models.BooleanField(default=False)
    results_delete = models.BooleanField(default=False)
    testimonial_view = models.BooleanField(default=False)
    testimonial_add = models.BooleanField(default=False)
    testimonial_edit = models.BooleanField(default=False)
    testimonial_delete = models.BooleanField(default=False)
    coupon_view = models.BooleanField(default=False)
    coupon_add = models.BooleanField(default=False)
    coupon_edit = models.BooleanField(default=False)
    coupon_delete = models.BooleanField(default=False)
    channel_view = models.BooleanField(default=False)
    channel_add = models.BooleanField(default=False)
    channel_edit = models.BooleanField(default=False)
    channel_delete = models.BooleanField(default=False)
    pricing_view = models.BooleanField(default=False)
    pricing_add = models.BooleanField(default=False)
    pricing_edit = models.BooleanField(default=False)
    pricing_delete = models.BooleanField(default=False)
    order_view = models.BooleanField(default=False)
    order_add = models.BooleanField(default=False)
    order_edit = models.BooleanField(default=False)
    order_delete = models.BooleanField(default=False)
    subscription_view = models.BooleanField(default=False)
    subscription_edit = models.BooleanField(default=False)
    user_view = models.BooleanField(default=False)
    user_add = models.BooleanField(default=False)
    user_edit = models.BooleanField(default=False)
    user_delete = models.BooleanField(default=False)
    userrole_view = models.BooleanField(default=False)
    userrole_add = models.BooleanField(default=False)
    userrole_edit = models.BooleanField(default=False)
    userrole_delete = models.BooleanField(default=False)
    faq_view = models.BooleanField(default=False)
    faq_add = models.BooleanField(default=False)
    faq_edit = models.BooleanField(default=False)
    faq_delete = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    def image_upload_to(self, instance=None):
        if instance:
            return os.path.join("Users", self.username, instance)
        return None

    email = models.EmailField(verbose_name="Email", null=True, unique=True)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(default="default/image.jpg", upload_to='profile_picture', blank=True)
    role = models.ForeignKey(Roles, default=1, on_delete=models.SET_DEFAULT)
    expiring_on = models.DateTimeField(default=datetime.now,null=False, blank=False)
    dark_mode = models.BooleanField(default=False)

    def is_active(self):
        if self.expiring_on:
            if self.expiring_on > timezone.now():
                return True
            elif self.expiring_on < timezone.now():
                return False
        else:
            return False
        
    def __str__(self):
        return self.username

class Channels(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=500, blank=True, null=True)
    telegram_channel_username = models.CharField(max_length=100, blank=True, null=True)
    telegram_channel_invite_link = models.CharField(max_length=100, blank=True, null=True)
    mt5_login = models.IntegerField(blank=True, null=True)
    mt5_password = models.CharField(max_length=100, blank=True, null=True)
    mt5_server_name = models.CharField(max_length=100, blank=True, null=True)
    education = models.BooleanField(default=False)

    def __str__(self):
        return self.name

# The "Subscription" table
class Subscription(models.Model):
    user = models.ForeignKey(get_user_model(), default=1, on_delete=models.SET_DEFAULT)
    channel = models.ForeignKey(Channels, on_delete=models.CASCADE)
    telegram_username = models.CharField(max_length=300, blank=True)
    is_active = models.BooleanField(default= False)
    subscribed_on = models.DateTimeField(default=datetime.now,null=False, blank=False)
    expiring_on = models.DateTimeField(default=datetime.now,null=False, blank=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'channel'], name='unique_user_channel')
        ]
         
# The "Pricing" table
class Pricing(models.Model):
    TYPE = (
        ('week', 'week'),
        ('month', 'month'),
        ('year', 'year'),
    )

    name = models.CharField(max_length=300, blank=True)
    channel = models.ForeignKey(Channels, on_delete=models.CASCADE)
    price = models.IntegerField()
    per = models.CharField(max_length=300)
    duration = models.IntegerField()
    date_type = models.CharField(max_length=100, choices=TYPE, default='month')
    discount = models.FloatField(default=0, validators=[MaxValueValidator(100), MinValueValidator(0)])
    
    @property
    def price_percentage(self):
        discount_amount = (self.discount / 100) * self.price
        discounted_price = self.price - discount_amount
        return discounted_price
    
    def __str__(self):
        return self.name

    
class Features(models.Model):
    text = models.CharField(max_length=300)
    pricing = models.ForeignKey(Pricing, default=1, on_delete=models.SET_DEFAULT)

class Coupon(models.Model):
    service = models.ForeignKey(Pricing, on_delete=models.CASCADE)
    code = models.CharField(max_length=100, unique=True)
    percentage = models.FloatField(default=0, validators=[MaxValueValidator(100), MinValueValidator(0)])

class Order(models.Model):
    TYPE = (
        ('cancelled', 'cancelled'),
        ('pending', 'pending'),
        ('approved', 'approved'),
    )
    
    name = models.ForeignKey(Pricing, on_delete=models.CASCADE)
    channel_name=models.CharField(max_length=150)
    user=models.ForeignKey(get_user_model(),on_delete=models.CASCADE)
    total_amt=models.FloatField()
    order_dt=models.DateTimeField(auto_now_add=True)
    payment_method=models.CharField(max_length=150)
    paid_status=models.CharField(choices=TYPE,default='pending',max_length=150)
    transfer_proof = models.ImageField(upload_to='payment_proof', blank=True)

class Trades(models.Model):
    message_id = models.CharField(max_length=150)
    trade_id = models.CharField(max_length=150)
    trade_ticket = models.CharField(max_length=150)
    pending = models.BooleanField(default=False)
    closed = models.BooleanField(default=False)
    sl= models.FloatField(default=0.0)
    tp= models.FloatField(default=0.0)
    entry= models.FloatField(default=0.0)
    date=models.DateTimeField(auto_now_add=True)

class SettingsManager(models.Manager):
    def get_or_create_settings(self):
        # Try to get the existing settings instance, or create a new one if it doesn't exist
        settings, created = self.get_or_create(pk=1)
        return settings

class Settings(models.Model):
    site_name = models.CharField(max_length=100, default="Site Name", verbose_name='Site Name')
    site_description = models.TextField(default="Site Description", verbose_name='Site Description')
    email_notification_enabled = models.BooleanField(default=True, verbose_name='Enable Email Notifications')
    smtp_server = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Server')
    smtp_port = models.PositiveIntegerField(blank=True, null=True, verbose_name='SMTP Port')
    smtp_username = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Username')
    smtp_password = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Password')
    telegram_api = models.IntegerField(blank=True, null=True)
    telegram_api_hash = models.CharField(max_length=100, blank=True, null=True)
    telegram_bot_token = models.CharField(max_length=100, blank=True, null=True)
    telegram_username = models.CharField(max_length=100, blank=True, null=True)
    telegram_phone_number = models.CharField(max_length=100, blank=True, null=True)
    telegram_session_name = models.CharField(max_length=100, blank=True, null=True)
    telegram_bot_session_name = models.CharField(max_length=100, blank=True, null=True)

    objects = SettingsManager()

    def __str__(self):
        return self.site_name

    class Meta:
        verbose_name = 'Settings'
        verbose_name_plural = 'Settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super(Settings, self).save(*args, **kwargs)