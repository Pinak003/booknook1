from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_page, name='booknook_login'),
    path('login/', views.login_page, name='booknook_login'),
    path('login_user/', views.login_user, name='login_user'),
    path('register/', views.register_page, name='booknook_sign'),
    path('signup_user/', views.signup_user, name='signup_user'),
    path('landing/', views.landing, name='landing'),
    path('api/recent-view/<int:product_id>/', views.track_recent_view, name='track_recent_view'),
    path('api/recent-views/', views.get_recent_views, name='get_recent_views'),
    path('api/cart/add/', views.add_to_cart_api, name='add_to_cart_api'),
    path('api/cart/update/', views.update_cart_quantity, name='update_cart_quantity'),
    path('api/cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('api/search/', views.search_products, name='search_products'),
    path('products/', views.product, name='products'),
    path('single_product/<int:product_id>/', views.single_product, name='single_product'),
    path('addtocart/', views.add_to_cart, name='addtocart'),
    path('about/', views.about, name='about'),
    path('profile/', views.profile, name='profile'),
    path('add_product/', views.add_product, name='add_product'),
]