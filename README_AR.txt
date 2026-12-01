بوت اقتراح يوزرات Telegram — نسخة Render Webhook

هذه النسخة معدّة لتعمل كـ Web Service على Render باستخدام Telegram Webhook،
بدلاً من polling. لا ترفع التوكن داخل الملفات أو GitHub.

الملفات:
- bot.py
- requirements.txt
- render.yaml

النشر من الآيفون:
1) أنشئ مستودعاً جديداً على GitHub واجعله Private.
2) ارفع الملفات الثلاثة الموجودة في هذا المجلد إلى جذر المستودع.
3) افتح Render ثم New (+) > Web Service.
4) اختر مستودع GitHub الذي أنشأته.
5) تأكد أن Plan هو Free، ثم أنشئ الخدمة.
6) من Render > الخدمة > Environment أضف:
   BOT_TOKEN = التوكن الجديد من BotFather
   WEBHOOK_PATH = telegram-webhook
7) احفظ التغييرات وانتظر نجاح Deploy.

مهم:
- لا تضع BOT_TOKEN في ملف bot.py أو GitHub أو محادثة عامة.
- إذا سبق وكشفت توكنك، استخدم /revoke في BotFather واعتمد الجديد فقط.
- الخدمة المجانية قد تدخل وضع الخمول وتتأخر أول استجابة عند إيقاظها.
- البوت يولّد اقتراحات وروابط فحص يدوي فقط؛ لا يؤكد توفر اليوزر آلياً.
- لا تستخدمه للوصول إلى حسابات الآخرين أو جمع كلمات المرور.
