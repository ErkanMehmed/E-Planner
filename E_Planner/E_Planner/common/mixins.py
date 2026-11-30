from django.contrib.auth.mixins import UserPassesTestMixin


class OwnerRequiredMixin(UserPassesTestMixin):
    owner_field = 'user'

    def get_object(self, queryset=None):
        if not hasattr(self, '_cached_object'):
            self._cached_object = super().get_object(queryset)
        return self._cached_object

    def test_func(self):
        owner_id = getattr(self.get_object(), f'{self.owner_field}_id')
        return owner_id == self.request.user.id