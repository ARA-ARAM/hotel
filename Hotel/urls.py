from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('rooms/', views.room_list, name='rooms'),
    path('services/', views.service_list, name='services'),
    path('gallery/', views.gallery, name='gallery'),
    # path('contact/', views.contact, name='contact'),
    
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', views.register, name='register'),

    # --- روابط الحجز ---
    path('book/<int:room_id>/', views.booking_view, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('edit-booking/<int:booking_id>/', views.edit_booking, name='edit_booking'),
    # ... الروابط السابقة ...
    
    # لوحة التحكم
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/add-room/', views.add_room, name='add_room'),
    path('dashboard/edit-room/<int:room_id>/', views.edit_room, name='edit_room'),
    path('dashboard/delete-room/<int:room_id>/', views.delete_room, name='delete_room'),
    # Service management via site (admin only)
    path('dashboard/services/', views.admin_services, name='admin_services'),
    path('dashboard/services/add/', views.add_service, name='add_service'),
    path('dashboard/services/edit/<int:service_id>/', views.edit_service, name='edit_service'),
    path('dashboard/services/delete/<int:service_id>/', views.delete_service, name='delete_service'),
    # Contact messages management (admin only)
    path('dashboard/messages/', views.admin_messages, name='admin_messages'),
    path('dashboard/messages/<int:message_id>/', views.view_message, name='view_message'),
    path('dashboard/messages/delete/<int:message_id>/', views.delete_message, name='delete_message'),
]