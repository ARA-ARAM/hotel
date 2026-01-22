from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, Service, Booking, ContactMessage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import user_passes_test
from .forms import RoomForm, ServiceForm, ContactForm
from django.db.models import Sum
import datetime
from django.utils import timezone


def home(request):
    # جلب أول 3 غرف لعرضها في الصفحة الرئيسية كـ "مميزة"
    featured_rooms = Room.objects.all()[:3]
    return render(request, 'index.html', {'rooms': featured_rooms})

def room_list(request):
    # جلب جميع الغرف لصفحة الغرف
    rooms = Room.objects.all()
    return render(request, 'rooms.html', {'rooms': rooms})

def service_list(request):
    # جلب جميع الخدمات
    services = Service.objects.all()
    return render(request, 'services.html', {'services': services})

def gallery(request):
    # جلب الغرف لعرض صورها في المعرض
    rooms = Room.objects.all()
    return render(request, 'gallery.html', {'rooms': rooms})

# def contact(request):
#     if request.method == 'POST':
#         form = ContactForm(request.POST)
#         if form.is_valid():
#             ContactMessage.objects.create(
#                 name=form.cleaned_data['name'],
#                 email=form.cleaned_data['email'],
#                 subject=form.cleaned_data.get('subject',''),
#                 message=form.cleaned_data['message']
#             )
#             messages.success(request, 'تم إرسال رسالتك بنجاح!')
#             return redirect('contact')
#     else:
#         form = ContactForm()
#     return render(request, 'contact.html', {'form': form})


@login_required(login_url="login")
def booking_view(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    if request.method == "POST":
        check_in = request.POST.get("check_in")
        check_out = request.POST.get("check_out")

        # تحويل القيم إلى تواريخ
        try:
            check_in_dt = datetime.date.fromisoformat(check_in)
            check_out_dt = datetime.date.fromisoformat(check_out)
        except Exception:
            messages.error(request, "تواريخ غير صالحة")
            return render(request, "booking.html", {"room": room})

        # منع الحجز بتاريخ في الماضي
        today = timezone.now().date()
        if check_in_dt < today:
            messages.error(request, "لا يمكن اختيار تاريخ وصول قبل تاريخ اليوم")
            return render(request, "booking.html", {"room": room})

        # التحقق من منطقية التواريخ
        if check_in_dt >= check_out_dt:
            messages.error(request, "تاريخ الخروج يجب أن يكون بعد تاريخ الدخول")
            return render(request, "booking.html", {"room": room})

        # التحقق من تعارض الحجوزات
        if Booking.conflicts(room, check_in_dt, check_out_dt):
            messages.error(
                request,
                "هذه الغرفة محجوزة في الفترة المحددة. الرجاء اختيار تواريخ أخرى.",
            )
            return render(request, "booking.html", {"room": room})

        # إنشاء الحجز
        Booking.objects.create(
            user=request.user, room=room, check_in=check_in_dt, check_out=check_out_dt
        )

        messages.success(request, "تم الحجز بنجاح")
        return redirect("my_bookings")

    return render(request, "booking.html", {"room": room})


@login_required(login_url='login')
def my_bookings(request):
    # عرض حجوزات المستخدم الحالي فقط (Read)
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'my_bookings.html', {'bookings': bookings})
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # تسجيل الدخول تلقائياً بعد التسجيل
            messages.success(request, 'تم إنشاء الحساب بنجاح!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})
# دالة لحذف الحجز (Delete)
@login_required(login_url='login')
def cancel_booking(request, booking_id):
    # نستخدم get_object_or_404 مع user=request.user لضمان أن المستخدم لا يحذف حجز شخص آخر
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    booking.delete()
    messages.warning(request, 'تم إلغاء الحجز بنجاح.')
    return redirect('my_bookings')


# تعديل الحجز من قبل المالك
@login_required(login_url='login')
def edit_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        try:
            check_in_dt = datetime.date.fromisoformat(check_in)
            check_out_dt = datetime.date.fromisoformat(check_out)
        except Exception:
            messages.error(request, 'تواريخ غير صالحة')
            return render(request, 'edit_booking.html', {'booking': booking})

        if check_in_dt >= check_out_dt:
            messages.error(request, 'تاريخ الخروج يجب أن يكون بعد تاريخ الدخول')
            return render(request, 'edit_booking.html', {'booking': booking})

        # تحقق من التداخل مع حجوزات أخرى مستثنياً الحجز الحالي
        if Booking.conflicts(booking.room, check_in_dt, check_out_dt, exclude_booking_id=booking.id):
            messages.error(request, 'التواريخ تتداخل مع حجز آخر')
            return render(request, 'edit_booking.html', {'booking': booking})

        booking.check_in = check_in_dt
        booking.check_out = check_out_dt
        booking.save()
        messages.success(request, 'تم تعديل الحجز بنجاح')
        return redirect('my_bookings')
    return render(request, 'edit_booking.html', {'booking': booking})


# دالة للتأكد أن المستخدم مدير
def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def admin_dashboard(request):
    # إحصائيات
    total_rooms = Room.objects.count()
    total_bookings = Booking.objects.count()
    total_messages = ContactMessage.objects.count()
    # حساب مجموع الأرباح (اختياري)
    # ملاحظة: السعر في الغرفة لليلة الواحدة، الحساب الدقيق يحتاج ضرب السعر في عدد الليالي
    # هنا سنعرض فقط عدد الحجوزات كمثال مبسط
    
    rooms = Room.objects.all()
    bookings = Booking.objects.all().order_by('-created_at')
    messages = ContactMessage.objects.all().order_by('-sent_at')

    context = {
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'total_messages': total_messages,
        'rooms': rooms,
        'bookings': bookings,
        'messages': messages,
    }
    return render(request, 'dashboard.html', context)


# --- Service CRUD (admin only) ---
@user_passes_test(is_admin)
def admin_services(request):
    services = Service.objects.all()
    return render(request, 'admin_services.html', {'services': services})


@user_passes_test(is_admin)
def add_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم إضافة الخدمة')
            return redirect('admin_services')
    else:
        form = ServiceForm()
    return render(request, 'service_form.html', {'form': form, 'title': 'إضافة خدمة'})


@user_passes_test(is_admin)
def edit_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم تعديل الخدمة')
            return redirect('admin_services')
    else:
        form = ServiceForm(instance=service)
    return render(request, 'service_form.html', {'form': form, 'title': 'تعديل خدمة'})


@user_passes_test(is_admin)
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    service.delete()
    messages.success(request, 'تم حذف الخدمة')
    return redirect('admin_services')


# --- ContactMessage management (admin) ---
@user_passes_test(is_admin)
def admin_messages(request):
    messages_qs = ContactMessage.objects.all().order_by('-sent_at')
    return render(request, 'messages_list.html', {'messages': messages_qs})


@user_passes_test(is_admin)
def view_message(request, message_id):
    msg = get_object_or_404(ContactMessage, id=message_id)
    return render(request, 'message_detail.html', {'message': msg})


@user_passes_test(is_admin)
def delete_message(request, message_id):
    msg = get_object_or_404(ContactMessage, id=message_id)
    msg.delete()
    messages.success(request, 'تم حذف الرسالة')
    return redirect('admin_messages')

# إضافة غرفة جديدة
@user_passes_test(is_admin)
def add_room(request):
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم إضافة الغرفة بنجاح')
            return redirect('admin_dashboard')
    else:
        form = RoomForm()
    return render(request, 'room_form.html', {'form': form, 'title': 'إضافة غرفة جديدة'})

# تعديل غرفة
@user_passes_test(is_admin)
def edit_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم تعديل الغرفة بنجاح')
            return redirect('admin_dashboard')
    else:
        form = RoomForm(instance=room)
    return render(request, 'room_form.html', {'form': form, 'title': 'تعديل الغرفة'})

# حذف غرفة
@user_passes_test(is_admin)
def delete_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    room.delete()
    messages.success(request, 'تم حذف الغرفة')
    return redirect('admin_dashboard')