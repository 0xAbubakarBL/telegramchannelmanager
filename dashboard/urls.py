from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('dark_mode/<mode_option>/', views.dark_mode, name='dark_mode'),
    #Pricing
    path('pricing/', views.pricing, name='pricing'),
    path('pricing_add/', views.add_pricing, name='add_pricing'),
    path('pricing/<int:pricing_id>/edit/', views.edit_pricing, name='edit_pricing'),
    path('pricing/<int:pricing_id>/delete/', views.delete_pricing, name='delete_pricing'),
    #Coupon
    path('coupon/', views.coupon, name='coupon'),
    path('coupon_add/', views.add_coupon, name='add_coupon'),
    path('coupon/<int:coupon_id>/edit/', views.edit_coupon, name='edit_coupon'),
    path('coupon/<int:coupon_id>/delete/', views.delete_coupon, name='delete_coupon'),
    #Testimonials
    path('testimonial/', views.testimonial, name='testimonial'),
    path('testimonial_add/', views.add_testimonial, name='add_testimonial'),
    path('testimonial/<int:testimonial_id>/edit/', views.edit_testimonial, name='edit_testimonial'),
    path('testimonial/<int:testimonial_id>/delete/', views.delete_testimonial, name='delete_testimonial'),
    #Results
    path('result/', views.result, name='result'),
    path('result_add/', views.add_result, name='add_result'),
    path('result/<int:result_id>/edit/', views.edit_result, name='edit_result'),
    path('result/<int:result_id>/delete/', views.delete_result, name='delete_result'),
    #Orders
    path('order/', views.order, name='order'),
    path('order_add/', views.add_order, name='add_order'),
    path('order/<int:order_id>/edit/', views.edit_order, name='edit_order'),
    path('order/<int:order_id>/<str:status>/change_status/', views.change_order_status, name='change_order_status'),
    path('order/<int:order_id>/delete/', views.delete_order, name='delete_order'),
    #Faq
    path('faq/', views.faq, name='faq'),
    path('faq_add/', views.add_faq, name='add_faq'),
    path('faq/<int:faq_id>/edit/', views.edit_faq, name='edit_faq'),
    path('faq/<int:faq_id>/delete/', views.delete_faq, name='delete_faq'),
    #Faq
    path('customer/', views.customer, name='customer'),
    path('customer_add/', views.add_customer, name='add_customer'),
    path('customer/<int:customer_id>/edit/', views.edit_customer, name='edit_customer'),
    path('customer/<int:customer_id>/delete/', views.delete_customer, name='delete_customer'),
    path('customer/<int:customer_id>/change_password/', views.change_customer_password, name='change_customer_password'),
    #role
    path('role/', views.role, name='role'),
    path('role_add/', views.add_role, name='add_role'),
    path('role/<int:role_id>/edit/', views.edit_role, name='edit_role'),
    path('role/<int:role_id>/delete/', views.delete_role, name='delete_role'),
    #channel
    path('channel/', views.channel, name='channel'),
    path('channel_add/', views.add_channel, name='add_channel'),
    path('channel/<int:channel_id>/edit/', views.edit_channel, name='edit_channel'),
    path('channel/<int:channel_id>/delete/', views.delete_channel, name='delete_channel'),
    #Mt5 to Telegram
    path('mt5_to_telegram/<int:channel_id>', views.mt5_to_telegram, name='mt5_to_telegram'),
    #Subscriptions
    path('subscription/', views.subscription, name='subscription'),
    path('add_to_all/<int:sub_time>/<str:sub_type>', views.add_to_all, name='add_to_all'),
    path('add_subscription/<int:sub_time>/<str:sub_type>/<int:user_id>/<int:channel>', views.add_subscription, name='add_subscription'),
]