rules_version = '2';

// قواعد أمان جولي مود. الزبونة تُنشئ حجزاً فقط (لا تقرأ ولا تعدّل ولا تحذف). المديرة وحدها تقرأ وتدير.
// __ADMIN_EMAILS__ يُستبدل بقائمة بريد المديرات عند النشر (node build-rules.mjs a@x.com,b@y.com).
service cloud.firestore {
  match /databases/{database}/documents {

    function isAdmin() {
      return request.auth != null
        && request.auth.token.email in [__ADMIN_EMAILS__];
    }

    function cfg() { return get(/databases/$(database)/documents/config/public).data; }

    // توقيت دمشق = UTC+3 (بلا توقيت صيفي)
    function dm() { return request.time + duration.value(3, 'h'); }
    function pad(n) { return n < 10 ? '0' + string(n) : string(n); }
    function todayStr() { return string(dm().year()) + '-' + pad(dm().month()) + '-' + pad(dm().day()); }

    function bookingFields() {
      return ['code', 'phone', 'name', 'note', 'serviceId', 'serviceName', 'date', 'time', 'price', 'deposit',
              'pay', 'txn', 'status', 'createdAt', 'reg', 'serviceId2', 'serviceName2', 'payChoice', 'payAmount'];
    }

    // الحجز المقبول من الزبونة (يُكتب كاملاً: إنشاء، أو إعادة حجز فوق حجز ملغي)
    function validBooking(id) {
      let d = request.resource.data;
      let c = cfg();
      return d.keys().hasOnly(bookingFields())
        && d.keys().hasAll(bookingFields())
        && id.matches('^09[0-9]{8}$')
        && d.phone == id
        && d.code is string && d.code.matches('^JM-[A-Z0-9]{6}$')
        && d.name is string && d.name.size() >= 2 && d.name.size() <= 80
        && d.note is string && d.note.size() <= 400
        && d.serviceId is string && c.services.keys().hasAny([d.serviceId])
        && c.services[d.serviceId].available == true
        && d.serviceName == c.services[d.serviceId].name
        && d.serviceId2 is string && d.serviceName2 is string
        && (d.serviceId2 == ''
              ? d.serviceName2 == ''
              : (d.serviceId2 != d.serviceId
                 && c.services.keys().hasAny([d.serviceId2])
                 && c.services[d.serviceId2].available == true
                 && d.serviceName2 == c.services[d.serviceId2].name))
        && d.price is string && d.price.size() >= 1 && d.price.size() <= 80
        && d.deposit is string && d.deposit.size() <= 80
        && d.pay in ['cash', 'sham']
        && d.payChoice in ['min', 'full', 'custom']
        && d.payAmount is string && d.payAmount.size() <= 80
        // الحد الأدنى دائماً العربون: الحضور بلا مبلغ، وشام كاش إمّا العربون أو الكامل أو مبلغ أعلى
        && (d.pay == 'cash' ? (d.payChoice == 'min' && d.payAmount == '') : d.payAmount.size() >= 1)
        && (d.pay == 'sham' && d.payChoice == 'min' ? d.payAmount == d.deposit : true)
        && (d.payChoice == 'full' ? d.payAmount == d.price : true)
        && d.status == (d.pay == 'sham' ? 'بانتظار التأكيد' : 'بانتظار الحضور')
        && d.txn is string && d.txn.size() <= 60
        && d.reg is string && d.reg.size() <= 30
        && d.createdAt == request.time
        && d.date is string && d.date.matches('^20[0-9]{2}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$')
        && d.date >= todayStr()
        && d.time is string && d.time.matches('^[0-9]{2}:(00|30)$') && d.time >= '09:30' && d.time <= '19:30'
        // الحجز مفتوح فقط بعد انطلاق العرض (يطابق ما تفرضه الصفحة)
        && c.offerFrom is number && c.offerFrom > 0 && c.offerFrom <= request.time.toMillis()
        // الوصل: شام كاش يلزمه وصل يُكتب في العملية نفسها، والحضور لا وصل له
        && (d.pay == 'sham'
              ? (existsAfter(/databases/$(database)/documents/receipts/$(id))
                 && getAfter(/databases/$(database)/documents/receipts/$(id)).data.code == d.code)
              : !existsAfter(/databases/$(database)/documents/receipts/$(id)));
    }

    function validReceipt(id) {
      let d = request.resource.data;
      return d.keys().hasOnly(['code', 'mime', 'data'])
        && id.matches('^09[0-9]{8}$')
        && d.mime in ['image/jpeg', 'image/png', 'image/webp', 'application/pdf']
        && d.data is string && d.data.size() > 100 && d.data.size() <= 450000
        && d.code is string
        && existsAfter(/databases/$(database)/documents/bookings/$(id))
        && getAfter(/databases/$(database)/documents/bookings/$(id)).data.code == d.code
        && getAfter(/databases/$(database)/documents/bookings/$(id)).data.pay == 'sham';
    }

    match /config/public {
      allow read: if true;
      allow write: if isAdmin();
    }
    match /config/{other} {
      allow read, write: if isAdmin();
    }

    match /bookings/{id} {
      allow read, delete: if isAdmin();
      allow create: if validBooking(id);
      // إعادة الحجز بالرقم نفسه مسموحة فقط إن كان الحجز السابق ملغياً
      allow update: if isAdmin() || (resource.data.status == 'ملغي' && validBooking(id));
    }

    match /receipts/{id} {
      allow read, delete: if isAdmin();
      allow create: if validReceipt(id);
      allow update: if isAdmin() || (validReceipt(id) && get(/databases/$(database)/documents/bookings/$(id)).data.status == 'ملغي');
    }
  }
}
