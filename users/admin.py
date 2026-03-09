from django.contrib import admin

from users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'telegram_name', 'phone_number', 'is_staff')
    search_fields = ('username', 'email', 'telegram_name')
    list_filter = ('is_staff', 'is_active')
