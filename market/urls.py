"""
URL configuration for market project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.home, name="home"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path('forgot-password/', views.forgot_password_send_otp, name='forgot_password_send_otp'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('create-new-password/', views.create_new_password, name='create_new_password'),

    path("logout/", views.logout_view, name="logout"),
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.add_product, name='add_product'),

    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("add-to-cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/", views.cart_view, name="cart_view"),
    path("cart/remove/<int:product_id>/", views.remove_cart_item, name="remove_cart_item"),
    path("cart/update/<int:product_id>/", views.update_cart, name="update_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    path('category/<int:category_id>/', views.product_list_by_category, name='product_list_by_category'),
    path('products/<int:product_id>/add-stock/', views.add_stock, name='add_stock'),
    path('products/<int:product_id>/update-stock/', views.update_stock, name='update_stock'),
    path("my-orders/", views.my_orders, name="user_orders"),
    path("my-addresses/", views.user_addresses, name="user_addresses"),
    path("cart/increase/<int:product_id>/", views.increase_qty, name="increase_qty"),
    path("cart/decrease/<int:product_id>/", views.decrease_qty, name="decrease_qty"),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),  # Profile by ID
    path('profile/', views.user_profile, name='my_profile'),  # Optional: logged-in user's profile
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    # path("payment-success/", views.payment_success, name="payment_success"),
    # path("payment-cancel/", views.payment_cancel, name="payment_cancel"),
    path("watchlist/", views.watchlist_view, name="watchlist_view"),
    path("watchlist/add/<int:product_id>/", views.add_to_watchlist, name="add_to_watchlist"),
    path("watchlist/remove/<int:product_id>/", views.remove_from_watchlist, name="remove_from_watchlist"),
    path("watchlist/toggle/<int:product_id>/", views.toggle_watchlist, name="toggle_watchlist"),
    path("mobile-login/", views.mobile_login, name="mobile_login"),
    path("payment-success/", views.payment_success, name="payment_success"),















]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

