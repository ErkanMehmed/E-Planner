from django.contrib import admin
from accounts.models import AppUser, UserProfile
from django.contrib.auth.admin import UserAdmin


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    inlines = [UserProfileInline]
    list_display = ('username', 'email', 'is_staff', 'is_superuser', 'get_groups')
    search_fields = ('username', 'email')
    add_fieldsets = UserAdmin.add_fieldsets + ((None, {'fields': ('email',)}),)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('groups')

    def get_inline_instances(self, request, obj=None):
        if obj is None:
            return []
        return super().get_inline_instances(request, obj)

    @admin.display(description='Groups')
    def get_groups(self, obj):
        return ', '.join(group.name for group in obj.groups.all())
