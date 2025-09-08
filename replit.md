📌 Auto Litsenziya Web Site Support Bot
ℹ️ Loyihaga umumiy qarash

Auto Litsenziya Web Site Support Bot – bu avtolitsenziya web-sayti foydalanuvchilariga yordam beradigan avtomatlashtirilgan Telegram bot. Botning asosiy maqsadi — foydalanuvchilarga tezkor qo‘llab-quvvatlash, savollariga javob berish va sayt xizmatlaridan foydalanishni yengillashtirishdir.

🎯 Maqsadlari

Foydalanuvchilarga tezkor yordam ko‘rsatish.

Savol-javoblarni avtomatlashtirish.

Adminlar uchun superadmin paneli orqali boshqaruv imkoniyati yaratish.

Sayt xizmatlari bilan integratsiya qilish (masalan, foydalanuvchi ma’lumotlarini olish, litsenziya statusini tekshirish, xabar yuborish).

⚙️ Texnologiyalar

Til: Python 3

Kutubxona:

python-telegram-bot
 yoki aiogram

Ma’lumotlar bazasi: SQLite / PostgreSQL (kerak bo‘lsa)

Qo‘shimcha: dotenv (tokenlarni yashirish uchun)

🚀 Asosiy funksiyalar

🔑 Superadmin login (login va parol orqali)

👨‍💼 Admin panel

foydalanuvchilarni boshqarish

statistikani ko‘rish

🤖 Avtomatik javoblar – foydalanuvchi savol bersa, bot javob qaytaradi

📄 Auto Litsenziya web-sayti bilan integratsiya

📢 Yangiliklar va xabarlar yuborish

📂 Loyihaning tuzilishi
UzbekBot/
│── main.py            # Asosiy ishga tushirish fayli
│── config.py          # Token va sozlamalar
│── cmd_handler.py     # Buyruqlarni qayta ishlash
│── msg_handler.py     # Oddiy xabarlarni qayta ishlash
│── requirements.txt   # Kutubxonalar ro'yxati
│── .env               # Maxfiy tokenlar (GitHub’ga qo‘shilmaydi)

▶️ Ishga tushirish
python main.py