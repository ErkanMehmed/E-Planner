from django.contrib import admin
from registrations.models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('guest', 'event', 'event_starts', 'booked_at')
    list_filter = ('event__status', 'booked_at')
    search_fields = ('guest__username', 'guest__email', 'event__title')
    list_select_related = ('guest', 'event')
    raw_id_fields = ('guest', 'event')
    readonly_fields = ('booked_at',)
    date_hierarchy = 'booked_at'
    ordering = ('-booked_at',)

    @admin.display(description='Starts', ordering='event__starts_at')
    def event_starts(self, obj):
        return obj.event.starts_at

    def has_add_permission(self, request):
        return False
