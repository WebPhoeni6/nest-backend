from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from shop.products.models import Product, Weight


class CartView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def add_to_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    product_id = request.data.get("product_id")
    weight_id = request.data.get("weight_id")  # 👈 Get weight_id from request
    quantity = request.data.get("quantity", 1)

    try:
        product = Product.objects.get(id=product_id, is_active=True)
    except Product.DoesNotExist:
        return Response(
            {"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if not product.in_stock or product.quantity < quantity:
        return Response(
            {"error": "Insufficient Stock"}, status=status.HTTP_400_BAD_REQUEST
        )

    # Handle weight validation if weight_id is provided
    weight = None
    if weight_id:
        try:
            weight = Weight.objects.get(id=weight_id, product=product)
        except Weight.DoesNotExist:
            return Response(
                {"error": "Invalid weight option for this product"},
                status=status.HTTP_400_BAD_REQUEST,
            )

    # 👈 KEY FIX: Include weight in the get_or_create lookup
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        weight=weight,  # 👈 This is the critical addition!
        defaults={"quantity": quantity},
    )

    if not created:
        # update existing items
        new_quantity = cart_item.quantity + quantity
        if product.quantity < new_quantity:
            return Response(
                {"error": "Insufficient stock"}, status=status.HTTP_400_BAD_REQUEST
            )
        cart_item.quantity = new_quantity
        cart_item.save()

    serializer = CartItemSerializer(cart_item, context={"request": request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = request.data.get("quantity", 1)

    if quantity <= 0:
        cart_item.delete()
        return Response(
            {"message": "Item removed from cart"}, status=status.HTTP_204_NO_CONTENT
        )
    if cart_item.product.quantity < quantity:
        return Response(
            {"error": "Insufficient stock"}, status=status.HTTP_400_BAD_REQUEST
        )
    cart_item.quantity = quantity
    cart_item.save()

    serializer = CartItemSerializer(cart_item, context={"request": request})
    return Response(serializer.data)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return Response(
        {"message": "Item removed from cart"}, status=status.HTTP_204_NO_CONTENT
    )


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def clear_cart(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    return Response({"message": "Cart Cleared"}, status=status.HTTP_204_NO_CONTENT)
