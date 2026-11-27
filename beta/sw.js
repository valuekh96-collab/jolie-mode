/* مشغّل الخدمة للوحة الإدارة: يتيح التثبيت على الشاشة الرئيسية وعرض الإشعارات. لا يخزّن شيئاً ولا يعترض الطلبات. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function () { /* يمرّ الطلب إلى الشبكة كما هو */ });
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) { if ('focus' in list[i]) return list[i].focus(); }
    return self.clients.openWindow('./admin.html');
  }));
});
