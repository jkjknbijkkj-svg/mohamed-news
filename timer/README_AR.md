# مؤقت خارجي للنشر (Cloudflare)

مواعيد GitHub تتأخر أو لا تعمل أحيانًا (يوم 13 ديسمبر لم يعمل أي موعد من 9 صباحًا حتى 11 ليلًا بتوقيت الجزائر).
هذا المؤقت على Cloudflare يطلب من GitHub تشغيل النشر كل نصف ساعة، ومواعيد GitHub تبقى احتياطًا.
التشغيل الزائد لا يضر: إذا لم يحن موعد منشور ينتهي التشغيل فورًا، والمنشور لا يُنشر مرتين.

## الخطوات من الهاتف

1. **رمز GitHub:** GitHub ← Settings ← Developer settings ← Personal access tokens ← Fine-grained tokens ← Generate new token.
   - Repository access: Only select repositories ← mohamed-news
   - Permissions ← Repository permissions ← Actions: Read and write
   - انسخ الرمز ولا ترسله لأحد.
2. **إنشاء العامل:** Cloudflare ← Workers & Pages ← Create ← Create Worker ← اسم `mohamed-news-timer` ← Deploy ← Edit code.
   احذف الكود الموجود، والصق محتوى `timer/cloudflare-worker.js` كاملًا، ثم Deploy.
3. **السر:** صفحة العامل ← Settings ← Variables and Secrets ← Add ← النوع Secret، الاسم `GH_TOKEN`، والقيمة هي الرمز من الخطوة 1.
4. **التوقيت:** Settings ← Trigger events (Triggers) ← Add ← Cron Triggers ← اكتب `*/30 6-21 * * *` ← Add.

للتأكد: افتح عنوان العامل، يجب أن تظهر عبارة `timer ready`.
