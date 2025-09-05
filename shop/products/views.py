from django.shortcuts import render
from rest_framework import generics, filters
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Product, Category, Brand
from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    CategorySerializer,
    BrandSerializer,
)


class ProductListView(generics.ListAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductListSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category", "brand", "is_new", "is_featured"]
    search_fields = ["title", "description", "category__name", "brand__name"]
    ordering_fields = ["price", "created_at", "sold"]
    ordering = ["-created_at"]


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductDetailSerializer
    lookup_field = "id"


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class BrandListView(generics.ListAPIView):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer


@api_view(["GET"])
def featured_products(request):
    products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    serializer = ProductListSerializer(
        products, many=True, context={"request": request}
    )
    return Response(serializer.data)


@api_view(["GET"])
def new_products(request):
    products = Product.objects.filter(is_new=True, is_active=True)[:8]
    serializer = ProductListSerializer(products, many=True, context={"requst": request})
    return Response(serializer.data)
