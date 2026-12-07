from django.contrib import admin
from .models import CustomUser, Subscription, Pricing,Roles, Channels, Settings

admin.site.register(Channels)
admin.site.register(Pricing)
admin.site.register(Roles)
admin.site.register(CustomUser)
admin.site.register(Subscription)
admin.site.register(Settings)