from django.contrib import admin
from .models import WasteCategory, Service


@admin.register(WasteCategory)
class WasteCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'pricing_type', 'is_active')
    list_filter = ('pricing_type', 'is_active')
    search_fields = ('name',)
    filter_horizontal = ('categories',)