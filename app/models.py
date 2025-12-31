from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils.text import slugify


# User model
class Signup(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=256)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save()

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.name

# Category
class Category(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)

    def __str__(self):
        return self.name

# Product
class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255, null=True, blank=True)
    sku = models.CharField(max_length=100, unique=True, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    mrp = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)  # 1kg, 500g etc.
    barcode = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='product_images/', null=True, blank=True)  # <--- Added Image Field

    updated_at = models.DateTimeField(auto_now=True)

    # ---------------- SKU Auto Generation ----------------
    def generate_sku(self):
        name_part = slugify(self.name).upper().replace("-", "")
        unit_part = slugify(self.unit).upper().replace("-", "")
        return f"{name_part}-{unit_part}"

    def save(self, *args, **kwargs):
        if not self.sku:
            base_sku = self.generate_sku()
            sku = base_sku
            counter = 1
            while Product.objects.filter(sku=sku).exclude(id=self.id).exists():
                sku = f"{base_sku}-{counter}"
                counter += 1
            self.sku = sku
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# Stock
class Stock(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='stock')
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


class Order(models.Model):
    PAYMENT_STATUS = (
        ("ORDERED", "Payment Success - Ordered"),
        ("CANCELED", "Payment Not Completed - Canceled"),
    )

    user = models.ForeignKey(Signup, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="CANCELED"
    )
    created_at = models.DateTimeField(auto_now_add=True)

# Order Items
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    # product_name = models.CharField(max_length=100)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()



from django.db import models
from django.contrib.auth.models import User  # or your custom Signup model

class Address(models.Model):
    user = models.ForeignKey('Signup', on_delete=models.CASCADE)  # link to your user model
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)



from django.db import models
from .models import Signup, Product

class Watchlist(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.name} - {self.product.name}"



from django.db import models
from django.utils import timezone


class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(default=timezone.now)

    def is_valid(self):
        # OTP valid for 10 minutes
        return (timezone.now() - self.created_at).total_seconds() <= 600
