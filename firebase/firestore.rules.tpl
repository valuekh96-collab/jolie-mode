rules_version = '2';

// قواعد أمان جولي مود. الزبونة تُنشئ حجزاً فقط (لا تقرأ ولا تعدّل ولا تحذف). المديرة وحدها تقرأ وتدير.
// كل حجز مستند مستقل برقمه (JM-XXXXXX) ولا يُكتب فوقه أبداً، فيبقى السجل كاملاً. مستند active/{هاتف} قفل «حجز واحد لكل رقم»: يُحذف عند الإلغاء.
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
              'pay', 'txn', 'status', 'createdAt', 'reg', 'serviceId2', 'serviceName2', 'payChoice', 'payAmount', 'date2', 'time2'];
    }

    // الحجز المقبول من الزبونة: إنشاء فقط، ويلزمه قفل الهاتف في العملية نفسها
    function validBooking(id) {
      let d = request.resource.data;
      let c = cfg();
      return d.keys().hasOnly(bookingFields())
        && d.keys().hasAll(bookingFields())
        && id.matches('^JM-[A-Z0-9]{6}$')
        && d.code == id
        && d.phone is string && d.phone.matches('^09[0-9]{8}$')
        && existsAfter(/databases/$(database)/documents/active/$(d.phone))
        && getAfter(/databases/$(database)/documents/active/$(d.phone)).data.code == d.code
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
        // الدفع في الصالون: لا موعد يسبق أول يوم للتثبيت، ولا حجز بعد انتهاء أيام التثبيت
        && (d.pay == 'sham' || (
              (c.pay.get('cashFrom', '') == '' || (d.date >= c.pay.get('cashFrom', '') && (d.date2 == '' || d.date2 >= c.pay.get('cashFrom', ''))))
              && (c.pay.get('cashTo', '') == '' || todayStr() <= c.pay.get('cashTo', ''))))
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
        && d.time is string && d.time.matches('^[0-9]{2}:[0-5][0-9]$') && d.time >= '09:30' && d.time <= '19:30'
        // موعد منفصل للخدمة الثانية (اختياري): يلزمه خدمة ثانية، وتاريخ لم يمضِ، وساعة ضمن الدوام
        && d.date2 is string && d.time2 is string
        && (d.date2 == ''
              ? d.time2 == ''
              : (d.serviceId2 != ''
                 && d.date2.matches('^20[0-9]{2}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$') && d.date2 >= todayStr()
                 && d.time2.matches('^[0-9]{2}:[0-5][0-9]$') && d.time2 >= '09:30' && d.time2 <= '19:30'))
        // الحجز مفتوح فقط بعد انطلاق العرض (يطابق ما تفرضه الصفحة)
        && c.offerFrom is number && c.offerFrom > 0 && c.offerFrom <= request.time.toMillis()
        // الوصل: شام كاش يلزمه وصل يُكتب في العملية نفسها، والحضور لا وصل له
        && (d.pay == 'sham'
              ? (existsAfter(/databases/$(database)/documents/receipts/$(id))
                 && getAfter(/databases/$(database)/documents/receipts/$(id)).data.code == d.code)
              : !existsAfter(/databases/$(database)/documents/receipts/$(id)));
    }

    // تقييم تجربة الحجز: مرة واحدة لكل حجز حقيقي، نجوم 1-5 وملاحظة اختيارية
    function validFeedback(id) {
      let d = request.resource.data;
      return d.keys().hasOnly(['code', 'stars', 'comment', 'createdAt'])
        && id.matches('^JM-[A-Z0-9]{6}$')
        && d.code == id
        && d.stars is int && d.stars >= 1 && d.stars <= 5
        && d.comment is string && d.comment.size() <= 400
        && d.createdAt == request.time
        && exists(/databases/$(database)/documents/bookings/$(id));
    }

    function validReceipt(id) {
      let d = request.resource.data;
      return d.keys().hasOnly(['code', 'mime', 'data'])
        && id.matches('^JM-[A-Z0-9]{6}$')
        && d.mime in ['image/jpeg', 'image/png', 'image/webp', 'application/pdf']
        && d.data is string && d.data.size() > 100 && d.data.size() <= 450000
        && d.code is string
        && existsAfter(/databases/$(database)/documents/bookings/$(id))
        && getAfter(/databases/$(database)/documents/bookings/$(id)).data.code == d.code
        && (getAfter(/databases/$(database)/documents/bookings/$(id)).data.pay == 'sham'
            // أو زبونة حجزت «بالحضور» ثم قررت الدفع عبر شام كاش: وصلها يُكتب مع طلب التحويل نفسه
            || (existsAfter(/databases/$(database)/documents/switches/$(id))
                && get(/databases/$(database)/documents/bookings/$(id)).data.pay == 'cash'));
    }

    // طلب تحويل حجز «بالحضور» إلى شام كاش: ينشئه الزبون مرة واحدة مع الوصل، وتعتمده المديرة
    function validSwitch(id) {
      let d = request.resource.data;
      return d.keys().hasOnly(['code', 'payChoice', 'payAmount'])
        && id.matches('^JM-[A-Z0-9]{6}$')
        && d.code == id
        && d.payChoice in ['min', 'full', 'custom']
        && d.payAmount is string && d.payAmount.size() <= 20
        && exists(/databases/$(database)/documents/bookings/$(id))
        && get(/databases/$(database)/documents/bookings/$(id)).data.pay == 'cash'
        && get(/databases/$(database)/documents/bookings/$(id)).data.status == 'بانتظار الحضور'
        && existsAfter(/databases/$(database)/documents/receipts/$(id))
        && getAfter(/databases/$(database)/documents/receipts/$(id)).data.code == d.code;
    }

    match /config/public {
      allow read: if true;
      allow write: if isAdmin();
    }
    match /config/{other} {
      allow read, write: if isAdmin();
    }

    match /bookings/{id} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || validBooking(id);
    }

    match /feedback/{id} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || validFeedback(id);
    }

    match /switches/{id} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || validSwitch(id);
    }

    match /receipts/{id} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || validReceipt(id);
    }

    // قفل «حجز واحد لكل رقم هاتف»: يُنشأ مع الحجز ولا يُنشأ ثانية ما دام موجوداً. تحذفه المديرة عند الإلغاء.
    match /active/{phone} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || (phone.matches('^09[0-9]{8}$')
        && request.resource.data.keys().hasOnly(['code'])
        && request.resource.data.code is string
        && existsAfter(/databases/$(database)/documents/bookings/$(request.resource.data.code))
        && getAfter(/databases/$(database)/documents/bookings/$(request.resource.data.code)).data.phone == phone);
    }
  }
}
