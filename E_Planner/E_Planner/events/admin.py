from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html
from registrations.models import Booking
from events.models import Category, Event


class BookingInline(admin.TabularInline):
    model = Booking
    extra = 0
    raw_id_fields = ('guest',)
    readonly_fields = ('booked_at',)

    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    ordering = ('name',)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'starts_at', 'status', 'venue', 'organizer', 'booked', 'max_attendees')
    list_filter = ('status', 'categories', 'venue__city')
    search_fields = ('title', 'venue__name', 'organizer__username')
    list_select_related = ('venue', 'organizer')
    date_hierarchy = 'starts_at'
    raw_id_fields = ('organizer',)
    filter_horizontal = ('categories',)
    readonly_fields = ('created_at', 'updated_at', 'photo_preview')
    inlines = [BookingInline]
    actions = ['mark_closed', 'mark_cancelled']

    fieldsets = (
        ('Basic', {'fields': ('title', 'description', 'status')}),
        ('When and where', {'fields': ('starts_at', 'ends_at', 'venue', 'max_attendees')}),
        ('People and tags', {'fields': ('organizer', 'categories')}),
        ('Media', {'fields': ('image', 'photo_preview')}),
        ('Record', {'fields': ('created_at', 'updated_at')}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(booked_total=Count('attendees', distinct=True))

    @admin.display(description='Booked', ordering='booked_total')
    def booked(self, obj):
        return obj.booked_total

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        if not obj.image:
            return '-'
        return format_html('<img src="{}" style="height: 60px;">', obj.image.url)

    @admin.action(description='Event is closed')
    def mark_closed(self, request, queryset):
        updated = queryset.update(status=Event.Status.CLOSED)
        self.message_user(request, f'{updated} events have been closed.')

    @admin.action(description='Event is cancelled')
    def mark_cancelled(self, request, queryset):
        updated = queryset.update(status=Event.Status.CANCELLED)
        self.message_user(request, f'{updated} events have been cancelled.')
