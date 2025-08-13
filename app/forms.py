from django import forms
from .models import Userdata, Product, Ad, RecentView


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Userdata
        fields = ['Name', 'Email', 'Mobile', 'Password']

    def clean_Email(self):
        email = self.cleaned_data.get('Email')
        if Userdata.objects.filter(Email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_Mobile(self):
        mobile = self.cleaned_data.get('Mobile')
        if mobile and Userdata.objects.filter(Mobile=mobile).exists():
            raise forms.ValidationError("This mobile number is already registered.")
        return mobile


class LoginForm(forms.Form):
    Email = forms.EmailField(max_length=100)
    Password = forms.CharField(widget=forms.PasswordInput)


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'category', 'description', 'image', 'author', 'sortdescription']


class AdForm(forms.ModelForm):
    class Meta:
        model = Ad
        fields = ['image', 'offer', 'category']


class RecentForm(forms.ModelForm):
    class Meta:
        model = RecentView
        fields = ['user', 'product']
