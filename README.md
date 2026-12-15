# TITAN - مشروع الطوارئ وإدارة الأزمات (نسخة تشغيل تجريبية)

هذا المشروع يعمل محلياً ببيانات **افتراضية (Mock)**.

## الفكرة
جهاز/حساس (لاحقاً ESP32) يرسل قراءات -> الخادم يحللها -> يحفظها في قاعدة بيانات -> يطلق تنبيه -> تظهر النتيجة على لوحة التحكم.
(اختياري: إرسال التنبيه مباشرة إلى Telegram.)

## ما داخل المشروع
- `backend/app.py` : خادم Flask + SQLite + API + منطق التنبيهات.
- `dashboard/index.html` : لوحة تحكم عربية تعرض القراءات والتنبيهات.
- `simulator/simulate.py` : محاكي يرسل قراءات وهمية (بديل الحساس للتجربة).
- `.env` : الإعدادات.

## التشغيل خطوة بخطوة (Windows / PowerShell)

### 1) افتح Terminal في مجلد المشروع
```powershell
cd "C:\Users\user\OneDrive\Pictures\Documents\Default Project"
```

### 2) (اختياري) أنشئ بيئة افتراضية
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3) ثبّت المكتبات
```powershell
pip install -r requirements.txt
```
(إذا ثبّتّها سابقاً لا تحتاج تعيد.)

### 4) شغّل الخادم (Terminal 1)
```powershell
python backend/app.py
```
المتوقع:
`TITAN backend running on http://127.0.0.1:5000 (mode=mock)`

### 5) افتح لوحة التحكم
افتح المتصفح:
http://127.0.0.1:5000

### 6) شغّل محاكي البيانات (Terminal 2)
افتح نافذة PowerShell ثانية:
```powershell
cd "C:\Users\user\OneDrive\Pictures\Documents\Default Project"
# إذا فعّلت venv فعّلها هنا أيضاً
.\.venv\Scripts\Activate.ps1
python simulator/simulate.py
```
سيتم إرسال قراءة كل 10 ثواني (وأحياناً قراءة خطر لتجربة التنبيه).

### 7) اختبار تنبيه سريع
- من لوحة التحكم اضغط زر **"إرسال تنبيه تجريبي"**.
- أو من Terminal:
```powershell
python simulator/simulate.py --once --danger
```

## (اختياري) تفعيل تنبيه Telegram
1. أنشئ بوت Telegram عبر @BotFather وخذ الـ Token.
2. احصل على chat_id الخاص بك.
3. افتح ملف `.env` وعدّل:
```env
TELEGRAM_BOT_TOKEN=ضع_التوكن_هنا
TELEGRAM_CHAT_ID=ضع_chat_id_هنا
```
4. أعد تشغيل الخادم (`python backend/app.py`).
5. اضغط "إرسال تنبيه تجريبي" وسيصلك التنبيه على Telegram.

> إذا تركت قيم Telegram فارغة، النظام سيعمل بشكل طبيعي (لوحة تحكم + تنبيهات داخل النظام) بدون Telegram.

## كيف تحوّل من بيانات افتراضية إلى بيانات حقيقية لاحقاً

حالياً: `DATA_MODE=mock` والمحاكي هو مصدر البيانات.

عند توفر الحساس/الجهاز الحقيقي:
1. اجعل الجهاز يرسل POST إلى:
   `http://<IP-الكمبيوتر>:5000/api/readings`
   ببيانات JSON مثل:
   ```json
   {
     "patient_id": "p1",
     "heart_rate": 92,
     "spo2": 97,
     "glucose": 110,
     "temperature": 36.8,
     "source": "esp32"
   }
   ```
2. عدّل `.env`:
   ```env
   DATA_MODE=real
   TITAN_HOST=0.0.0.0
   ```
   (`0.0.0.0` ليسمح بالاتصال من جهاز على نفس الشبكة)
3. أعد تشغيل الخادم.
4. أوقف المحاكي (`simulate.py`).
5. اعرف IP الكمبيوتر على الشبكة:
   ```powershell
   ipconfig
   ```
   واستخدمه في كود الجهاز بدل `127.0.0.1`.

ملاحظة: MAX30102 يقيس عادة النبض وSpO2 (وليس السكر مباشرة). حقل `glucose` مرن ويمكن إرساله من مصدر آخر أو إدخال يدوي لاحقاً.

## روابط API المفيدة
- `GET /api/health` فحص الخادم
- `GET /api/readings` القراءات
- `GET /api/alerts` التنبيهات
- `POST /api/readings` إرسال قراءة جديدة
- `POST /api/alerts/test` إرسال تنبيه تجريبي
