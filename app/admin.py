from django.contrib import admin
from .models import Userdata, Category, Ad, Product, RecentView

class UserdataAdmin(admin.ModelAdmin):
    list_display = ('Name', 'Email', 'Mobile', 'Password')

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'description', 'image', 'author', 'category', 'sortdescription')

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')

class AdAdmin(admin.ModelAdmin):
    list_display = ('image', 'offer', 'category')

class RecentViewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'viewed_at')

admin.site.register(Userdata, UserdataAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Ad, AdAdmin)
admin.site.register(RecentView, RecentViewAdmin)