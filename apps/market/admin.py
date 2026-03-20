from django.contrib import admin

from apps.market.models import Order, OrderItem, Product


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "currency", "stock", "is_available")
    list_filter = ("currency", "is_available")
    search_fields = ("name",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "buyer", "total_amount", "currency", "status", "created_at")
    list_filter = ("currency", "status")
    inlines = [OrderItemInline]
