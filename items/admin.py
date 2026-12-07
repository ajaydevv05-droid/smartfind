
from django.contrib import admin
from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'item_name',
        'category',
        'item_type',
        'status',
        'reported_by',
        'created_at',
    )

    list_filter = ('item_type', 'status', 'category')
    search_fields = ('item_name', 'location', 'color')
