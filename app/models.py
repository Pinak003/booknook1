from django.db import models
from django.contrib.auth.models import User



class Userdata(models.Model):
    Name = models.CharField(max_length=100)
    Email = models.EmailField(max_length=100, unique=True, null=True)
    Mobile = models.CharField(max_length=10, unique=True, null=True, blank=True)
    Password = models.CharField(max_length=128)
    
    def __str__(self):
        return self.Name
    
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name
    
class Ad(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    image = models.ImageField(upload_to='ads/') 
    offer = models.TextField()
    
    def __str__(self):
        return self.offer
    
class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)  
    author = models.CharField(max_length=200, null=True, blank=True) 
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField()
    sortdescription = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='products/')
    secondary_image = models.ImageField(upload_to='products/', null=True, blank=True)
    
    def __str__(self):
        return self.name

class RecentView(models.Model):
    user = models.ForeignKey(Userdata, on_delete=models.CASCADE)  # or Django's User
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.user} viewed {self.product}"