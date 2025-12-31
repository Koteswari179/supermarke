from django import forms
from .models import Signup, Category, Product

class SignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = Signup
        fields = ["name", "email", "password", "mobile_number"]

class LoginForm(forms.Form):
    identifier = forms.CharField(label="Email or Name")
    password = forms.CharField(widget=forms.PasswordInput)

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "image"]

# class ProductForm(forms.ModelForm):
#     class Meta:
#         model = Product
#         fields = ["name", "category", "price", "sku", "image"]


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category', 'name', 'brand', 'price', 'mrp',
            'unit', 'barcode', 'description', 'image'
        ]

class ForgotPasswordForm(forms.Form):
    email = forms.EmailField()


class ResetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password") != cleaned.get("confirm_password"):
            raise forms.ValidationError("Passwords do not match")
        return cleaned
