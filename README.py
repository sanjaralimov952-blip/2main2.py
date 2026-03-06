# 2main2.py
from django.db import models
from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import serializers
from django.db.models import Avg, Count


# =======================
# MODELS
# =======================

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")

    def __str__(self):
        return self.title


class Review(models.Model):
    text = models.TextField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    stars = models.IntegerField()  # 1 - 5 rating

    def __str__(self):
        return f"{self.product.title} - {self.stars}"


# =======================
# SERIALIZERS
# =======================

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = "__all__"


class ProductReviewSerializer(serializers.ModelSerializer):
    reviews = ReviewSerializer(many=True)
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "title", "price", "reviews", "rating"]

    def get_rating(self, obj):
        avg = obj.reviews.aggregate(avg=Avg("stars"))["avg"]
        if avg:
            return round(avg, 2)
        return 0


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "products_count"]


# =======================
# VIEWS
# =======================

@api_view(["GET"])
def products_with_reviews(request):
    products = Product.objects.all()
    serializer = ProductReviewSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def categories_list(request):
    categories = Category.objects.annotate(products_count=Count("products"))
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)


# =======================
# URLS
# =======================

urlpatterns = [
    path("api/v1/products/reviews/", products_with_reviews),
    path("api/v1/categories/", categories_list),
]
