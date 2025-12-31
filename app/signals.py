from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.conf import settings

from .models import Stock, Watchlist

@receiver(pre_save, sender=Stock)
def notify_watchlist_users(sender, instance, **kwargs):
    """
    Send HTML email to users when product goes Out of Stock or Back in Stock
    """

    # Old quantity
    if instance.pk:
        old_quantity = Stock.objects.get(pk=instance.pk).quantity
    else:
        old_quantity = 0

    new_quantity = instance.quantity
    product = instance.product

    # Get watchlist users
    watchlist_items = Watchlist.objects.filter(product=product).select_related("user")
    if not watchlist_items.exists():
        return

    for item in watchlist_items:
        user = item.user
        if not user.email:
            continue

        # BACK IN STOCK
        if old_quantity <= 0 and new_quantity > 0:
            subject = f"{product.name} is Back in Stock 🎉"
            html_content = f"""
<html>
<body style="font-family:Arial,sans-serif; line-height:1.5;">
    <h2 style="color:green;">Good news, {user.name}! 🎉</h2>
    <p>The product <strong>{product.name}</strong> is now <span style="color:green;">BACK IN STOCK</span>.</p>
    <p>Price: <strong>₹{product.price}</strong></p>
    {'<img src="' + product.image.url + '" width="200">' if product.image else ''}
    <p><a href="http://yourdomain.com/product/{product.id}" 
          style="display:inline-block;padding:10px 20px;background:#28a745;color:white;text-decoration:none;border-radius:5px;">View Product</a></p>
    <p>Hurry before it goes out of stock again!</p>
    <hr>
    <p>Your Store Team</p>
</body>
</html>
"""
        # OUT OF STOCK
        elif old_quantity > 0 and new_quantity <= 0:
            subject = f"{product.name} is Out of Stock ❌"
            html_content = f"""
<html>
<body style="font-family:Arial,sans-serif; line-height:1.5;">
    <h2 style="color:red;">Hi {user.name},</h2>
    <p>The product <strong>{product.name}</strong> is currently <span style="color:red;">OUT OF STOCK</span> ❌.</p>
    {'<img src="' + product.image.url + '" width="200">' if product.image else ''}
    <p>We will notify you as soon as it becomes available again.</p>
    <hr>
    <p>Your Store Team</p>
</body>
</html>
"""
        else:
            continue  # no email if quantity not changed meaningfully

        # Send HTML email
        email = EmailMultiAlternatives(
            subject=subject,
            body=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)
