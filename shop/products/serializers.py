from rest_framework import serializers
from .models import Product, Category, Brand, ProductImage, ProductReview, Weight


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = "__all__"


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = "__all__"


class ProductReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = ProductReview
        fields = [
            "id",
            "user_name",
            "rating",
            "comment",
            "created_at",
        ]


class WeightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Weight
        fields = ["id", "value", "price", "discount_price"]


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    brand_name = serializers.CharField(source="brand.name", read_only=True)
    seller_name = serializers.CharField(source="seller.username", read_only=True)
    primary_image = serializers.SerializerMethodField()
    weights = WeightSerializer(many=True, read_only=True)  # ✅ nested serializer

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "price",
            "discount_price",
            "final_price",
            "weights",
            "discount_percentage",
            "category_name",
            "brand_name",
            "seller_name",
            "quantity",
            "sold",
            "in_stock",
            "is_new",
            "is_featured",
            "average_rating",
            "primary_image",
        ]

    def get_primary_image(self, obj):
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image:
            return self.context["request"].build_absolute_uri(primary_image.image.url)
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    seller_name = serializers.CharField(source="seller.username", read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)
    weights = WeightSerializer(many=True, read_only=True)  # ✅ nested serializer

    # db calculated fields
    final_price = serializers.SerializerMethodField()
    discount_percentage = serializers.SerializerMethodField()
    in_stock = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = "__all__"
        # db calculated fields
        extra_fields = [
            "final_price",
            "discount_percentage",
            "in_stock",
            "average_rating",
        ]

    def get_final_price(self, obj):
        return obj.final_price

    def get_discount_percentage(self, obj):
        return obj.discount_percentage

    def get_in_stock(self, obj):
        return obj.in_stock

    def get_average_rating(self, obj):
        return obj.average_rating
