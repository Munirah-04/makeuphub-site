from django.urls import path
from . import views

app_name = 'shop' 

urlpatterns = [
path('', views.index, name='index'),
path('product/<int:id>', views.product_view, name='product'),
path('basket', views.basket_view, name='basket'),
path('order', views.order_view, name='order'),
path('login', views.login_view, name='login'),
path('logout', views.logout_view, name='logout'),
path('register', views.register_view, name='register'),
]