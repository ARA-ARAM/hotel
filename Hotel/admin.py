from django.contrib import admin
from .models import Room, Booking, Service, ContactMessage

# تنسيق العرض في لوحة التحكم
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_type', 'price', 'capacity')
    search_fields = ('name',)

class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'check_in', 'check_out', 'created_at')
    list_filter = ('check_in',)

admin.site.register(Room, RoomAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(Service)
admin.site.register(ContactMessage)