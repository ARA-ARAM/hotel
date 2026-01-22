from django.db import models
from django.contrib.auth.models import User # استيراد جدول المستخدمين الافتراضي
from django.core.exceptions import ValidationError

# 1. جدول الخدمات (يظهر في صفحة الخدمات)
class Service(models.Model):
    title = models.CharField(max_length=100, verbose_name="اسم الخدمة")
    description = models.TextField(verbose_name="وصف الخدمة")
    # يمكنك وضع كلاس الايقونة هنا اذا كنت تستخدم FontAwesome
    icon = models.CharField(max_length=50, blank=True, null=True, verbose_name="رمز الأيقونة")

    def __str__(self):
        return self.title

# 2. جدول الغرف (يظهر في صفحة الغرف)
class Room(models.Model):
    ROOM_TYPES = (
        ('single', 'فردية'),
        ('double', 'مزدوجة'),
        ('suite', 'جناح'),
        ('family', 'عائلية'),
    )
    
    name = models.CharField(max_length=100, verbose_name="اسم الغرفة")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="السعر لليلة")
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, verbose_name="نوع الغرفة")
    description = models.TextField(verbose_name="الوصف")
    image = models.ImageField(upload_to='room_images/', verbose_name="صورة الغرفة")
    capacity = models.IntegerField(default=2, verbose_name="عدد الأشخاص المسموح")

    def __str__(self):
        return f"{self.name} ({self.get_room_type_display()})"

# 3. جدول الحجوزات (أساس عمليات CRUD)
class Booking(models.Model):
    # علاقة مع المستخدم (One User -> Many Bookings)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', verbose_name="المستخدم")
    # علاقة مع الغرفة (One Room -> Many Bookings)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, verbose_name="الغرفة المحجوزة")
    
    check_in = models.DateField(verbose_name="تاريخ الدخول")
    check_out = models.DateField(verbose_name="تاريخ الخروج")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الحجز")
    
    def __str__(self):
        return f"حجز: {self.user.username} - {self.room.name}"

    @classmethod
    def conflicts(cls, room, check_in, check_out, exclude_booking_id=None):
        """Return True if the given date range conflicts with existing bookings for the same room."""
        qs = cls.objects.filter(room=room)
        if exclude_booking_id:
            qs = qs.exclude(id=exclude_booking_id)

        # Overlap if existing.check_in < check_out and existing.check_out > check_in
        conflicts = qs.filter(check_in__lt=check_out, check_out__gt=check_in)
        return conflicts.exists()

# 4. جدول رسائل التواصل (يخزن البيانات من صفحة اتصل بنا)
class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name="الاسم")
    email = models.EmailField(verbose_name="البريد الإلكتروني")
    subject = models.CharField(max_length=200, verbose_name="الموضوع", blank=True)
    message = models.TextField(verbose_name="الرسالة")
    sent_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإرسال")

    def __str__(self):
        return f"رسالة من {self.name}"