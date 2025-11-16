from django.conf import settings
from django.db import models
from shop.products.models import Product, Weight


class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    @property
    def total_items(self):  # 👈 move it here
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f"Cart for {self.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    weight = models.ForeignKey(
        Weight, null=True, blank=True, on_delete=models.SET_NULL
    )  # optional weight
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["cart", "product", "weight"]

    @property
    def subtotal(self):
        if self.weight:
            price = (
                self.weight.discount_price
                if self.weight.discount_price
                else self.weight.price
            )
            return price * self.quantity
        return self.product.final_price * self.quantity

    @property
    def weight_discount_price(self):
        """
        Expose discount price (if available) for serializer.
        """
        return self.weight.discount_price if self.weight else None

    @property
    def weight_label(self):
        return self.weight.label if self.weight else None

    @property
    def weight_value(self):
        return self.weight.value if self.weight else None

    @property
    def weight_price(self):
        return self.weight.price if self.weight else None

    def __str__(self):
        weight_info = f" ({self.weight.label})" if self.weight else ""
        return f"{self.quantity} x {self.product.title}{weight_info}"
