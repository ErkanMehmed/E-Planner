from django.core.validators import MaxValueValidator
from rest_framework import serializers
from venues.models import Venue
from events.models import Event


class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = ['id', 'name', 'city']

class EventSerializer(serializers.ModelSerializer):
    venue = VenueSerializer(read_only=True)
    categories = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')
    host = serializers.CharField(source='organizer.username', read_only=True)
    guest_count = serializers.IntegerField(read_only=True)
    spots_left = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ['id', 'title', 'starts_at', 'ends_at', 'status', 'venue', 'categories', 'host', 'guest_count', 'spots_left']
        read_only_fields = fields

    def get_spots_left(self, obj):
        return max(obj.max_attendees - obj.guest_count, 0)