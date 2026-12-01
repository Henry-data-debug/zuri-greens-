from django.contrib import admin
from .models import Flower


class FlowerAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_bestseller', 'is_new', 'is_seasonal']
    list_editable = ['category', 'price']
    search_fields = ['name', 'description']
    list_filter = ['category', 'is_bestseller', 'is_new', 'is_seasonal']


admin.site.register(Flower, FlowerAdmin)
