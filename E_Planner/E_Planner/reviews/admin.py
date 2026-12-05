from django.contrib import admin
from django.utils.text import Truncator

from reviews.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('event', 'author', 'starts', 'short_comment', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('comment', 'author__username', 'event__title')
    list_select_related = ('author', 'event')
    raw_id_fields = ('author', 'event')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    @admin.display(description='Rating', ordering='rating')
    def starts(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)

    @admin.display(description='Comment')
    def short_comment(self, obj):
        return Truncator(obj.comment).chars(60)
