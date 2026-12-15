# Telegram chek qabul qilish boti

## Muhim
- Bot Telegram ichida ishlaydi, ammo 24/7 ishlashi uchun kod doimiy ishlaydigan hosting/serverda turishi kerak.
- Bot faqat chek rasmini/faylini administratorga yuboradi. Chek rasmi to‘lovning o‘zi tasdig‘i emas: pul tushganini bank ilovasi yoki hisob ko‘chirmasidan tekshiring.
- PIN, CVV, SMS/OTP kodlarni hech qachon so‘ramang.
- Bot tokenini hech kimga yubormang va chatga joylamang.

## Administrator
Telegram ID: `8635459856`

## Ishga tushirish
1. BotFather orqali mavjud botingiz uchun yangi token oling (eski token oshkor bo‘lgan bo‘lsa, avval uni bekor qiling).
2. Hostingda Python 3.10+ muhitini yarating.
3. Ushbu papkadagi `requirements.txt` ni o‘rnating:
   `pip install -r requirements.txt`
4. Muhit o‘zgaruvchilarini sozlang:
   - `BOT_TOKEN` = BotFather bergan yangi token
   - `ADMIN_ID` = `8635459856`
5. `python bot.py` buyrug‘i bilan ishga tushiring.
6. Telegramda `@ZalivPaymentIbnsai_bot` ga `/start` yuboring.
7. Administrator akkauntidan `/admin` yuborib karta raqami va karta egasining ismini kiriting.

## Buyruqlar
- `/start` — til tanlash va foydalanuvchi menyusi
- `/admin` — administrator paneli
- `/myid` — Telegram ID ni ko‘rish

## Eslatma
Karta rekvizitlarini faqat o‘zingizga tegishli yoki foydalanishga ruxsatingiz bor karta uchun kiriting.
