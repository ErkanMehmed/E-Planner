from django.contrib import admin
from django.utils.html import format_html

from venues.models import Venue


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'capacity', 'created_by', 'created_at', 'photo_preview')
    list_filter = ('city', 'created_at')
    search_fields = ('name', 'address', 'city')
    list_select_related = ('created_by',)
    readonly_fields = ('created_at', 'photo_preview')
    raw_id_fields = ('created_by',)
    date_hierarchy = 'created_at'
    ordering = ('name',)

    fieldsets = (
        ('Basic info', {'fields': ('name', 'city', 'address', 'description')}),
        ('Details', {'fields': ('capacity', 'image', 'photo_preview')}),
        ('Ownership', {'fields': ('created_by', 'created_at')})
    )

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        if not obj.image:
            return '-'
        return format_html('<img src="{}" style="height: 60px;">', obj.image.url)
