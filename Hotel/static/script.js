document.addEventListener("DOMContentLoaded", () => {
  const topBtn = document.createElement("button");
  topBtn.id = "backToTop";
  topBtn.textContent = "⬆";
  Object.assign(topBtn.style, {
    position: "fixed",
    left: "20px",
    bottom: "20px",
    padding: "10px 12px",
    background: "#d4af37",
    color: "#08101a",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    display: "none",
    zIndex: 9999,
  });
  document.body.appendChild(topBtn);
  window.addEventListener("scroll", () => {
    topBtn.style.display = window.scrollY > 300 ? "block" : "none";
  });
  topBtn.addEventListener("click", () =>
    window.scrollTo({ top: 0, behavior: "smooth" })
  );

  document.querySelectorAll(".gallery-grid img").forEach((img) => {
    img.addEventListener("click", () => {
      window.open(img.src, "_blank");
    });
  });

  const contactForm = document.getElementById("contactForm");
  if (contactForm) {
    contactForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("c_name").value.trim();
      const email = document.getElementById("c_email").value.trim();
      const msg = document.getElementById("c_message").value.trim();
      if (!name || !email || !msg) {
        alert("يرجى تعبئة جميع الحقول.");
        return;
      }
      const messages = JSON.parse(
        localStorage.getItem("elite_messages") || "[]"
      );
      messages.push({
        id: Date.now(),
        name,
        email,
        msg,
        created: new Date().toISOString(),
      });
      localStorage.setItem("elite_messages", JSON.stringify(messages));
      contactForm.reset();
      const success = document.getElementById("contactSuccess");
      if (success) {
        success.classList.remove("hidden");
        setTimeout(() => success.classList.add("hidden"), 3500);
      }
      alert("تم إرسال رسالتك. شكراً لتواصلك معنا!");
    });
  }

  const bookingFormPage = document.getElementById("bookingFormPage");
  const b_checkin = document.getElementById("b_checkin");
  const b_checkout = document.getElementById("b_checkout");
  const b_room = document.getElementById("b_room");
  const calc_nights = document.getElementById("calc_nights");
  const calc_rate = document.getElementById("calc_rate");
  const calc_total = document.getElementById("calc_total");
  const bookingResult = document.getElementById("bookingResult");

  const priceMap = {
    Deluxe: 150,
    Business: 200,
    Family: 220,
    Royal: 350,
    Presidential: 500,
  };

  function calcNights(a, b) {
    if (!a || !b) return 0;
    const d1 = new Date(a),
      d2 = new Date(b);
    const diff = Math.round((d2 - d1) / (1000 * 60 * 60 * 24));
    return diff > 0 ? diff : 0;
  }
  function updatePricePreview() {
    if (!b_room || !b_checkin || !b_checkout) return;
    const nights = calcNights(b_checkin.value, b_checkout.value);
    const rate = priceMap[b_room.value] || 0;
    calc_nights.textContent = nights;
    calc_rate.textContent = `$${rate}`;
    calc_total.textContent = nights > 0 ? `$${rate * nights}` : `$0`;
  }

  if (b_checkin) {
    b_checkin.addEventListener("change", (e) => {
      if (!e.target.value) return;
      const d = new Date(e.target.value);
      d.setDate(d.getDate() + 1);
      b_checkout.min = d.toISOString().split("T")[0];
      updatePricePreview();
    });
  }
  if (b_checkout) b_checkout.addEventListener("change", updatePricePreview);
  if (b_room) b_room.addEventListener("change", updatePricePreview);

  if (bookingFormPage) {
    bookingFormPage.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("b_name").value.trim();
      const phone = document.getElementById("b_phone").value.trim();
      const origin = document.getElementById("b_origin").value.trim();
      const checkin = b_checkin.value;
      const checkout = b_checkout.value;
      const room = b_room.value;
      const guests = document.getElementById("b_guests").value || "1";
      const notes = document.getElementById("b_notes").value.trim();

      if (!name || !phone || !origin || !checkin || !checkout) {
        alert("يرجى تعبئة الحقول الأساسية (الاسم، الهاتف، المكان، التواريخ).");
        return;
      }
      const nights = calcNights(checkin, checkout);
      if (nights <= 0) {
        alert("تأكد أن تاريخ المغادرة بعد تاريخ الوصول.");
        return;
      }
      const rate = priceMap[room] || 0;
      const total = rate * nights;

      const booking = {
        id: "BKG-" + Date.now(),
        name,
        phone,
        origin,
        checkin,
        checkout,
        room,
        guests,
        nights,
        rate,
        total,
        notes,
        createdAt: new Date().toISOString(),
      };
      const stored = JSON.parse(localStorage.getItem("elite_bookings") || "[]");
      stored.push(booking);
      localStorage.setItem("elite_bookings", JSON.stringify(stored));

      if (bookingResult) {
        bookingResult.classList.remove("hidden");
        bookingResult.innerHTML = `
          <div style="padding:12px;">
            <div style="font-weight:900;color:#08101a;background:#fff;padding:6px;border-radius:6px;display:inline-block;">تم تأكيد الحجز ✅</div>
            <div class="muted small">رقم الحجز: ${booking.id}</div>
            <div style="margin-top:10px;color:#000">
              <strong>الاسم:</strong> ${booking.name}<br>
              <strong>الهاتف:</strong> ${booking.phone}<br>
              <strong>المدينة:</strong> ${booking.origin}<br>
              <strong>الغرفة:</strong> ${booking.room} · <strong>الليالي:</strong> ${booking.nights}<br>
              <strong>الإجمالي:</strong> $${booking.total}
            </div>
            <div style="margin-top:12px;"><a href="index.html" class="btn">العودة للرئيسية</a>
            <button id="printBooking" class="btn small" style="margin-right:8px;background:#fff;color:#08101a;">طباعة</button></div>
          </div>
        `;
        bookingResult.scrollIntoView({ behavior: "smooth" });
        const printBtn = document.getElementById("printBooking");
        printBtn?.addEventListener("click", () => {
          const pw = window.open("", "_blank");
          pw.document.write(
            `<pre style="font-family:Arial;">${JSON.stringify(
              booking,
              null,
              2
            )}</pre>`
          );
          pw.document.close();
          pw.print();
        });
      }

      bookingFormPage.reset();
      updatePricePreview();
      alert("تم حفظ الحجز. سنتواصل معك قريبًا. (عرض تجريبي)");
    });
  }

  function revealOnScroll() {
    document
      .querySelectorAll(".card, .feature, .room, .testimonial, .section-title")
      .forEach((el) => {
        const r = el.getBoundingClientRect();
        if (
          r.top <=
          (window.innerHeight || document.documentElement.clientHeight) - 80
        )
          el.style.opacity = 1;
        else el.style.opacity = 0.25;
      });
  }
  window.addEventListener("scroll", revealOnScroll);
  window.addEventListener("load", revealOnScroll);

  (function highlightNav() {
    const path = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav-links a").forEach((a) => {
      const href = a.getAttribute("href") || "";
      if (href === path) a.classList.add("active");
      else a.classList.remove("active");
    });
  })();
});
