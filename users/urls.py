from django.urls import path
from . import views

urlpatterns = [
    path("my_account/", views.my_account, name="my_account"),
    path('logout/', views.custom_logout, name='logout'),
    path('profile/<username>', views.profile, name='profile'),
    path('social/signup/', views.signup_redirect, name='signup_redirect'),
    path('my_orders', views.my_orders, name='my_orders'),
    path('my_subscription', views.my_subscription, name='my_subscription'),
]