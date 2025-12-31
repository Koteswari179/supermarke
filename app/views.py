from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Signup
from app.forms import SignupForm,LoginForm,CategoryForm,ProductForm

def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            messages.success(request, "Account created successfully! Login now.")
            return redirect("login")
    else:
        form = SignupForm()
    return render(request, "signup.html", {"form": form})
# login with user name or email,password

# def login_view(request):
#     if request.method == "POST":
#         form = LoginForm(request.POST)
#         if form.is_valid():
#             identifier = form.cleaned_data["identifier"]
#             password = form.cleaned_data["password"]
#             user = Signup.objects.filter(email=identifier).first() or Signup.objects.filter(name=identifier).first()
#             if not user:
#                 messages.error(request, "User not found.")
#             elif user.check_password(password):
#                 request.session["user_id"] = user.id
#                 request.session["user_name"] = user.name
#                 messages.success(request, f"Welcome {user.name}!")
#                 return redirect("home")
#             else:
#                 messages.error(request, "Invalid password.")
#     else:
#         form = LoginForm()
#         request.session.flush()
#     return render(request, "login.html", {"form": form})

# login with username ,email and password or mobile number

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Signup

def login_view(request):
    if request.method == "POST":
        # Check if mobile login form submitted
        if "mobile" in request.POST:
            mobile_number = request.POST.get("mobile")
            if mobile_number and mobile_number.isdigit() and len(mobile_number) == 10:
                user = Signup.objects.filter(mobile_number=mobile_number).first()
                if user:
                    request.session["user_id"] = user.id
                    request.session["user_name"] = user.name
                    return redirect("home")
                else:
                    messages.error(request, "Mobile number not registered.")
            else:
                messages.error(request, "Enter a valid 10-digit mobile number.")
        
        # Standard login form (email/name + password)
        else:
            identifier = request.POST.get("username")  # email or name
            password = request.POST.get("password")
            user = Signup.objects.filter(email=identifier).first() or Signup.objects.filter(name=identifier).first()
            
            if not user:
                messages.error(request, "User not found.")
            elif user.check_password(password):
                request.session["user_id"] = user.id
                request.session["user_name"] = user.name
                if user.email.lower() == "lakshmi@kvktechnoid.com":
                    messages.success(request, f"Welcome Admin {user.name}!")
                    return redirect("admin_dashboard")
                else:
                    messages.success(request, f"Welcome {user.name}!")
                    return redirect("home")
            else:
                messages.error(request, "Invalid password.")
    
    # GET request or form invalid
    request.session.flush()
    return render(request, "login.html")

# logout 
def logout_view(request):
    request.session.flush()
    messages.success(request, "Logged out successfully!")
    return redirect("home")

# home page

from .models import Category, Product, Stock

def home(request):
    categories = Category.objects.all()
    products = Product.objects.order_by("-id")[:10]

    user_id = request.session.get("user_id")
    watchlist_products = []

    if user_id:
        watchlist_products = Watchlist.objects.filter(
            user_id=user_id
        ).values_list("product_id", flat=True)

    return render(request, "home.html", {
        "categories": categories,
        "products": products,
        "watchlist_products": watchlist_products
    })

#  product details

from django.shortcuts import render, get_object_or_404
from .models import Product, Watchlist

def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    stock = getattr(product, "stock", None)

    user_id = request.session.get("user_id")
    watchlist_products = []

    if user_id:
        watchlist_products = Watchlist.objects.filter(
            user_id=user_id
        ).values_list("product_id", flat=True)

    return render(request, "product_detail.html", {
        "product": product,
        "stock": stock,
        "watchlist_products": watchlist_products
    })
# add to cart item
from django.shortcuts import redirect
from django.contrib import messages

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    stock_qty = product.stock.quantity if hasattr(product, "stock") else 0

    if stock_qty == 0:
        messages.error(request, f"{product.name} is out of stock!")
        return redirect("home")

    cart = request.session.get("cart", {})
    pid = str(product_id)

    if pid in cart:
        if cart[pid]["qty"] + 1 > stock_qty:
            messages.error(request, f"Only {stock_qty} units available!")
            return redirect("cart_view")
        cart[pid]["qty"] += 1
    else:
        cart[pid] = {"name": product.name, "price": float(product.price), "qty": 1, "image": product.image.url if product.image else ""}

    request.session["cart"] = cart
    messages.success(request, f"{product.name} added to cart!")
    return redirect("cart_view")


from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Product

# Increase Quantity
def increase_qty(request, product_id):
    cart = request.session.get("cart", {})
    pid = str(product_id)

    if pid not in cart:
        return redirect("cart_view")

    product = get_object_or_404(Product, id=product_id)
    stock_qty = product.stock.quantity if hasattr(product, "stock") else 0

    if cart[pid]["qty"] + 1 > stock_qty:
        messages.error(request, f"Only {stock_qty} units available!")
        return redirect("cart_view")

    cart[pid]["qty"] += 1
    request.session["cart"] = cart
    return redirect("cart_view")


# Decrease Quantity
def decrease_qty(request, product_id):
    cart = request.session.get("cart", {})
    pid = str(product_id)

    if pid not in cart:
        return redirect("cart_view")

    if cart[pid]["qty"] > 1:
        cart[pid]["qty"] -= 1
    else:
        del cart[pid]  # remove item if qty becomes zero

    request.session["cart"] = cart
    return redirect("cart_view")


# cart view all products
def cart_view(request):
    cart = request.session.get("cart", {})

    total_amount = 0
    total_quantity = 0

    # Calculate each item total
    for pid, item in cart.items():
        item['total_amount'] = item['price'] * item['qty']
        total_amount += item['total_amount']
        total_quantity += item['qty']

    return render(request, "cart.html", {
        "cart": cart,
        "total_amount": total_amount,
        "total_quantity": total_quantity,
        "cart_item_count": total_quantity,  # optional (for header)
    })

# remove the cart
def remove_cart_item(request, product_id):
    cart = request.session.get("cart", {})
    pid = str(product_id)
    if pid in cart:
        del cart[pid]
        request.session["cart"] = cart
        messages.success(request, "Item removed from cart")
    return redirect("cart_view")

# update the cart
def update_cart(request, product_id):
    if request.method == "POST":
        qty = int(request.POST.get("qty", 1))
        cart = request.session.get("cart", {})
        pid = str(product_id)
        if pid in cart:
            cart[pid]["qty"] = qty
            if qty <= 0:
                del cart[pid]
        request.session["cart"] = cart
    return redirect("cart_view")

# ceckout view to save orders address and order item save and will go pazorpaymnet page
import razorpay
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Signup, Order


def checkout(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = get_object_or_404(Signup, id=user_id)
    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Cart is empty!")
        return redirect("cart_view")

    # 🔹 Get all orders (latest first)
    orders = Order.objects.filter(user=user).order_by("-id")

    # 🔹 Remove duplicate addresses
    seen = set()
    previous_orders = []

    for order in orders:
        key = (order.name, order.phone, order.address)
        if key not in seen:
            seen.add(key)
            previous_orders.append(order)

    total_amount = sum(item["price"] * item["qty"] for item in cart.values())
    total_amount_paise = int(total_amount * 100)

    # Razorpay client
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    if request.method == "POST":

        selected_order_id = request.POST.get("selected_order")

        if selected_order_id:
            selected_order = get_object_or_404(
                Order, id=selected_order_id, user=user
            )
            name = selected_order.name
            phone = selected_order.phone
            address = selected_order.address
        else:
            name = request.POST.get("name")
            phone = request.POST.get("phone")
            address = request.POST.get("address")

            if not all([name, phone, address]):
                messages.error(request, "Please enter delivery details.")
                return redirect("checkout")

        # 🔹 Create Razorpay Order
        razorpay_order = client.order.create({
            "amount": total_amount_paise,
            "currency": "INR",
            "payment_capture": 1
        })

        # Store checkout data in session
        request.session["checkout_data"] = {
            "name": name,
            "phone": phone,
            "address": address,
            "razorpay_order_id": razorpay_order["id"],
            "total_amount": total_amount
        }

        return render(request, "razorpay_checkout.html", {
            "cart": cart,
            "total_amount": total_amount,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "razorpay_order_id": razorpay_order["id"],
            "user": user,
        })

    return render(request, "checkout.html", {
        "cart": cart,
        "total_amount": total_amount,
        "user": user,
        "previous_orders": previous_orders,
    })

# add the category 
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import CategoryForm
from .models import Category

def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added successfully!")
            return redirect('category_list')  # redirect to category listing page
    else:
        form = CategoryForm()

    return render(request, 'add_category.html', {'form': form})

# to show the all ctaegorylsit
def category_list(request):
    categories = Category.objects.all().order_by('-id')
    return render(request, 'category_list.html', {'categories': categories})



# to select the category will produsts page
from django.shortcuts import render, get_object_or_404
from .models import Category, Product


from django.shortcuts import render, get_object_or_404
from .models import Category, Product, Watchlist

def product_list_by_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category).order_by('-id')

    user_id = request.session.get("user_id")

    # Get product IDs already in watchlist
    watchlist_products = []
    if user_id:
        watchlist_products = Watchlist.objects.filter(
            user_id=user_id
        ).values_list("product_id", flat=True)

    return render(request, 'product_list_by_category.html', {
        'category': category,
        'products': products,
        'watchlist_products': watchlist_products
    })

# add the product in categories
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ProductForm
from .models import Product, Category

def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)  # Important: request.FILES for image
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' added successfully!")
            return redirect('product_list')
    else:
        form = ProductForm()

    categories = Category.objects.all()  # To show in form dropdown
    return render(request, "add_product.html", {"form": form, "categories": categories})

# products list
def product_list(request):
    products = Product.objects.select_related("category").all().order_by('-id')
    return render(request, "product_list.html", {"products": products})

# add the stock

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, Stock

def add_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Get or create stock for product
    stock, created = Stock.objects.get_or_create(product=product)

    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 0))
        if qty > 0:
            stock.quantity += qty
            stock.save()
            messages.success(request, f"Added {qty} units to {product.name} stock.")
        else:
            messages.error(request, "Quantity must be greater than 0.")
        return redirect('product_list')

    return render(request, 'add_stock.html', {'product': product, 'stock': stock})
# update the stock increase or increase
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from .models import Product, Stock

# Update Stock view
def update_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    stock, created = Stock.objects.get_or_create(product=product)

    if request.method == "POST":
        qty = int(request.POST.get("quantity", 0))
        action = request.POST.get("action")  # 'add' or 'subtract'

        if action == "add":
            stock.quantity += qty
        elif action == "subtract":
            stock.quantity = max(stock.quantity - qty, 0)

        stock.save()
        messages.success(request, f"Stock for {product.name} updated successfully.")
        return redirect("product_list")

    return render(request, "update_stock.html", {"product": product, "stock": stock})

# to show all order
from django.shortcuts import render, redirect
from .models import Order

def my_orders(request):
    # Get current user ID from session
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    # Fetch all orders for the current user
    orders = Order.objects.filter(user_id=user_id).order_by('-created_at')

    context = {
        "orders": orders
    }
    return render(request, "my_orders.html", context)


# all useer addresses
from django.shortcuts import render, redirect
from .models import Order, Signup, Address  # Assuming you have an Address model
from django.contrib import messages

def user_addresses(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = Signup.objects.get(id=user_id)

    # Handle new address submission
    if request.method == "POST":
        new_name = request.POST.get("new_name")
        new_phone = request.POST.get("new_phone")
        new_address = request.POST.get("new_address")
        if new_name and new_phone and new_address:
            Address.objects.create(user=user, name=new_name, phone=new_phone, address=new_address)
            messages.success(request, "New address added successfully!")
            return redirect("user_addresses")
        else:
            messages.error(request, "All fields are required to add a new address.")

    # Fetch all orders for the cu]rrent user
    all_orders = (
        Order.objects.filter(user=user)
        .order_by("-created_at")
        .values("name", "phone", "address")
    )

    # Remove duplicates
    seen = set()
    unique_addresses = []
    for addr in all_orders:
        key = (addr["name"], addr["phone"], addr["address"])
        if key not in seen:
            seen.add(key)
            unique_addresses.append(addr)

    # Fetch addresses from Address table
    saved_addresses = Address.objects.filter(user=user).order_by("-id")

    return render(request, "user_addresses.html", {
        "addresses": unique_addresses,
        "saved_addresses": saved_addresses,
        "user": user
    })


# user profile
from django.shortcuts import render, get_object_or_404, redirect
from .models import Signup  # Your user model

# User Profile View
def user_profile(request, user_id=None):
    """
    Display user profile page.
    If user_id is not provided, use the logged-in user's ID from session.
    """
    if not user_id:
        # If user_id not passed, get from session
        user_id = request.session.get('user_id')
        if not user_id:
            # Redirect to login if user not logged in
            return redirect('login')

    # Fetch user from database
    user = get_object_or_404(Signup, id=user_id)
    return render(request, 'user_profile.html', {'user': user})


# delete the product
from django.shortcuts import render, get_object_or_404, redirect
from .models import Product
from django.contrib import messages

def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    messages.success(request, f'Product "{product.name}" deleted successfully.')
    return redirect('product_list')  # Replace with your URL name for product list


from django.shortcuts import render

def admin_dashboard(request):
    # You can fetch products, orders, users, etc.
    return render(request, 'admin_dashboard.html')


# payment integration
# Razorpay
# add to watchlsit
from .models import Watchlist, Product
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages

def add_to_watchlist(request, product_id):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Please login to add to watchlist")
        return redirect("login")

    product = get_object_or_404(Product, id=product_id)
    watchlist, created = Watchlist.objects.get_or_create(
        user_id=user_id,
        product=product
    )

    if created:
        messages.success(request, f"{product.name} added to watchlist ❤️")
    else:
        messages.info(request, "Already in watchlist")

    return redirect(request.META.get('HTTP_REFERER', 'home'))

# remove to watchlsit
def remove_from_watchlist(request, product_id):
    user_id = request.session.get("user_id")
    Watchlist.objects.filter(user_id=user_id, product_id=product_id).delete()
    messages.success(request, "Removed from watchlist")
    return redirect("watchlist_view")

# to show all watchlist products
def watchlist_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    watchlist_items = Watchlist.objects.filter(user_id=user_id).select_related("product",'product__stock')
    return render(request, "watchlist.html", {"watchlist": watchlist_items})


from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Watchlist, Product

def toggle_watchlist(request, product_id):
    user_id = request.session.get("user_id")

    if not user_id:
        messages.error(request, "Please login to manage watchlist")
        return redirect("login")

    product = get_object_or_404(Product, id=product_id)

    watchlist_item = Watchlist.objects.filter(
        user_id=user_id,
        product=product
    ).first()

    if watchlist_item:
        watchlist_item.delete()
        messages.success(request, "Removed from watchlist 💔")
    else:
        Watchlist.objects.create(
            user_id=user_id,
            product=product
        )
        messages.success(request, f"{product.name} added to watchlist ❤️")

    return redirect(request.META.get('HTTP_REFERER', 'home'))


from django.shortcuts import render, redirect
from .models import Signup

def mobile_login(request):
    if request.method == "POST":
        mobile_number = request.POST.get("mobile")  # form field name remains 'mobile'

        # Validate mobile number
        if mobile_number and mobile_number.isdigit() and len(mobile_number) == 10:
            # Query using correct model field
            user = Signup.objects.filter(mobile_number=mobile_number).first()
            if user:
                request.session["user_id"] = user.id
                request.session["user_name"] = user.name
                return redirect("home")
            else:
                # Optional: Show error if mobile not found
                return render(request, "login.html", {"error": "Mobile number not registered."})

        else:
            # Optional: Show error if invalid number
            return render(request, "login.html", {"error": "Enter a valid 10-digit mobile number."})

    return redirect("login")

# send otp

import random
from django.shortcuts import render, redirect
from django.http import HttpResponse

# Simulated database
otp_storage = {}

def send_otp(request):
    if request.method == "POST":
        mobile = request.POST.get("mobile")
        otp = random.randint(100000, 999999)  # Generate 6-digit OTP
        otp_storage[mobile] = otp           # Store OTP temporarily
        print(f"OTP for {mobile}: {otp}")  # Display in console for testing
        return HttpResponse(f"OTP sent to {mobile} (check console for test)")
    return render(request, "send_otp.html")


from django.views.decorators.csrf import csrf_exempt


#payment success
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib import messages
from django.db import transaction
from .models import Signup, Order, OrderItem, Product

@csrf_exempt
def payment_success(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = get_object_or_404(Signup, id=user_id)
    cart = request.session.get("cart", {})
    checkout_data = request.session.get("checkout_data")

    if not cart or not checkout_data:
        messages.error(request, "Session expired")
        return redirect("home")

    with transaction.atomic():
        order = Order.objects.create(
            user=user,
            name=checkout_data["name"],
            phone=checkout_data["phone"],
            address=checkout_data["address"],   # ✅ USER ADDRESS
            total_amount=checkout_data["total_amount"],
            status="ORDERED"
        )

        for pid, item in cart.items():
            product = get_object_or_404(Product, id=pid)

            OrderItem.objects.create(
                order=order,
                product=product,
                price=item["price"],
                quantity=item["qty"]
            )

            # Reduce stock
            if hasattr(product, "stock"):
                product.stock.quantity -= item["qty"]
                product.stock.save()

    # Clear session
    request.session["cart"] = {}
    request.session.pop("checkout_data", None)

    # ✅ SHOW SUCCESS PAGE
    return render(request, "payment_success.html", {
        "order": order,
        "user": user
    })


#for got password
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import make_password
from .models import Signup
import random
from app.models import PasswordResetOTP

# Step 1: Send OTP
def forgot_password_send_otp(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        try:
            user = Signup.objects.get(email=email)
        except Signup.DoesNotExist:
            messages.error(request, "❌ Email not registered.")
            return redirect('forgot_password_send_otp')

        otp = str(random.randint(100000, 999999))
        PasswordResetOTP.objects.create(email=email, otp=otp)

        # Send OTP via email
        send_mail(
            subject='🔐 Your OTP for Password Reset',
            message=f'Your OTP is {otp}. It will expire in 10 minutes.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )

        request.session['reset_email'] = email
        messages.success(request, f"✅ OTP sent to {email}. Check your inbox.")
        return redirect('verify_otp')

    return render(request, 'forgot_password.html')


# Step 2: Verify OTP
def verify_otp(request):
    email = request.session.get('reset_email')
    if not email:
        messages.error(request, "Session expired. Try again.")
        return redirect('forgot_password_send_otp')

    if request.method == 'POST':
        otp_entered = request.POST.get('otp')
        try:
            otp_entry = PasswordResetOTP.objects.filter(email=email).latest('created_at')
        except PasswordResetOTP.DoesNotExist:
            messages.error(request, "OTP not found. Please resend.")
            return redirect('forgot_password_send_otp')

        if otp_entry.otp == otp_entered and otp_entry.is_valid():
            messages.success(request, "✅ OTP verified! Set your new password.")
            request.session['otp_verified'] = True
            return redirect('create_new_password')
        else:
            messages.error(request, "❌ Invalid or expired OTP.")
            return redirect('verify_otp')

    return render(request, 'verify_otp.html')


# Step 3: Create new password
def create_new_password(request):
    email = request.session.get('reset_email')
    otp_verified = request.session.get('otp_verified', False)

    if not email or not otp_verified:
        messages.error(request, "Session expired or not verified.")
        return redirect('forgot_password_send_otp')

    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "⚠️ Passwords do not match.")
            return redirect('create_new_password')

        user = Signup.objects.get(email=email)
        user.password = make_password(password)
        user.save()

        # Clear session
        del request.session['reset_email']
        del request.session['otp_verified']

        messages.success(request, "✅ Password reset successful! You can now sign in.")
        return redirect('login')

    return render(request, 'create_new_password.html')
