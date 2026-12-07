from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('results', views.results, name='results'),
    path('checkout/<int:price_id>', views.checkout, name='checkout'),
    path('checkout/westernunion_transfer/<int:price_id>/<int:discount_id>', views.westernunion_transfer, name='westernunion_transfer'),
    path('checkout/skrill_transfer/<int:price_id>/<int:discount_id>', views.skrill_transfer, name='skrill_transfer'),
    path('charge_nowpayments/<int:price_id>/<int:discount_id>', views.charge_nowpayments, name='charge_nowpayments'),
    path('charge_stripe/<int:price_id>/<int:discount_id>', views.charge_stripe, name='charge_stripe'),
    path('order_processing/<int:price_id>/<int:user_id>/<str:order_total>', views.order_processing, name='order_processing'),
    path('payment_error', views.payment_error, name='payment_error'),
]