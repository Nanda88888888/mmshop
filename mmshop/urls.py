"""
URL configuration for mmshop project.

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
from django.urls import path,re_path
from app import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.index),
    path("shop/",views.shop,name="shop"),
    path('search/',views.search_view,name='search_view'),
    path('about/us',views.about_us,name="about_us"),
    path("post/create",views.post_create,name='post_create'),
    path('post/update/<int:pk>/<int:category_id>/',views.post_update,name='post_update'),
    path('post/delete/<int:pk>/',views.post_delete,name='post_delete'),
    path('category/create',views.category_create,name='category_create'),
    path('category/<int:category_id>/',views.category_post,name='category_post'),
    path('category/update/<int:pk>/',views.category_update,name='category_update'),
    path('category/delete/<int:pk>/',views.category_delete,name='category_delete'),
    path("login/",views.login_view,name='login_view'),
    path("logout/",views.logout_view,name='logout_view'),
    path('register/',views.register,name='register'),
    path('profile/<int:pk>/',views.profile,name='profile'),
    path('profile/create/',views.profile_create,name='profile_create'),
    path('profile/update/<int:pk>/',views.profile_update,name='profile_update'),
    path('profile/delete/<int:pk>/',views.profile_delete,name='profile_delete'),
    path('payment/create/',views.payment_create,name='payment_create'),
    path('payment/update/<int:pk>/',views.payment_update,name='payment_update'),
    path('payment/delete/<int:pk>/',views.payment_delete,name='payment_delete'),
    path('order/amount/<int:pk>/',views.order_amount,name='order_amount'),
    path('order/create/<int:pk>/',views.order_create,name='order_create'),
    path('order/cancelled/<int:pk>/',views.order_cancelled,name='order_cancelled'),
    path('order/confirmed/<int:pk>/',views.order_confirmed,name='order_confirmed'),
    path('order/delete/<int:pk>/',views.order_delete,name='order_delete'),
    path('reorder/<int:pk>/',views.reorder,name='reorder'),
    path('request/admin/',views.request_admin,name='request_admin'),
    path('request/pending/',views.request_pending,name='request_pending'),
    path('request/approved/<int:pk>/',views.request_approved,name='request_approved'),
    path('request/cancelled/<int:pk>/',views.request_cancelled,name='request_cancelled'),
    path('request/resend/<int:pk>/',views.request_resend,name='request_resend'),
    path('forgot/password/',views.forgot_password,name='forgot_password'),
    path('verify/otp/',views.verify_otp,name='verify_otp'),
    path('reset/password/',views.reset_password,name='reset_password'),
    path("suggest/us/",views.suggest_us,name="suggest_us"),
    re_path(r"^.*/$",views.page_not_found,name='page not found')
]+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
