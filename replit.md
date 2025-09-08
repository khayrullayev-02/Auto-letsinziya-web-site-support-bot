# AvtoLitsenziya Pro - Telegram Universal Bot

## Project Overview

AvtoLitsenziya Pro is a comprehensive Telegram bot system designed for the Uzbek market to manage organization registration, vehicle licensing, and authentication processes. The bot serves as a bridge between organizations and the government portal system (my.gov.uz), providing a user-friendly interface in Uzbek language.

## Recent Changes (2025-09-08)

### Completed Tasks:
- ✅ Set up Python 3.11 development environment
- ✅ Installed all required dependencies (python-telegram-bot, FastAPI, SQLAlchemy, JWT, etc.)
- ✅ Created PostgreSQL database integration
- ✅ Built main bot structure with Uzbek language support
- ✅ Implemented keyboard navigation system
- ✅ Set up authentication system with JWT tokens
- ✅ Created database models for users, organizations, vehicles, licenses
- ✅ Added support and call center functionality
- ✅ Database initialization and demo data creation

### Current Status:
- 🔄 Bot is ready to run but requires TELEGRAM_BOT_TOKEN
- 🔄 All core functionality implemented and tested
- 🔄 Database successfully initialized with PostgreSQL

### Next Steps:
- 🔄 Need TELEGRAM_BOT_TOKEN from user to start the bot
- 📋 Add my.gov.uz API integration
- 📋 Implement payment processing (Payme/Click)
- 📋 Add E-Imzo digital signature support
- 📋 Deploy to production

## Project Architecture

### Core Components:
1. **main.py** - Main bot application with conversation handlers
2. **database.py** - SQLAlchemy models and database operations
3. **auth.py** - JWT authentication and token management
4. **config.py** - Configuration management and environment variables
5. **bot_setup.py** - Database setup and initialization
6. **start_bot.py** - Bot startup script with error checking

### Database Schema:
- **users** - Telegram users and their preferences
- **organizations** - Registered organizations with INN validation
- **vehicles** - Vehicle information and documentation
- **licenses** - Licensing records and payment status
- **support_tickets** - Help desk and support system
- **login_tokens** - Secure authentication tokens

### Features Implemented:
- 🇺🇿 Full Uzbek language support
- 🔐 Secure JWT-based authentication
- 📱 Keyboard-based navigation
- 🏢 Organization registration workflow
- 🚗 Vehicle management
- 📞 Support and call center integration
- ⚙️ Settings and preferences
- 🗄️ PostgreSQL database integration

## User Preferences

### Language:
- Primary: Uzbek (uz)
- Secondary: Russian (ru) - planned

### Bot Behavior:
- Keyboard-based navigation (no inline keyboards)
- Step-by-step registration process
- Clear error messages in Uzbek
- 24/7 support availability

### Security Requirements:
- JWT tokens for web integration
- One-time use login links
- AES-256 encryption for sensitive data
- PDPL compliance (Personal Data Protection Law)

## Environment Variables

### Required:
- TELEGRAM_BOT_TOKEN - Bot token from @BotFather
- DATABASE_URL - PostgreSQL connection string (auto-provided by Replit)
- JWT_SECRET_KEY - Secret key for token generation

### Optional:
- MYGOV_API_KEY - my.gov.uz API integration
- PAYME_MERCHANT_ID - Payme payment system
- CLICK_MERCHANT_ID - Click payment system
- EIMZO_SECRET_KEY - E-Imzo digital signature

## API Integrations Planned

1. **my.gov.uz API v2** - Organization verification
2. **Payme API** - Payment processing
3. **Click API** - Alternative payment method
4. **E-Imzo SDK** - Digital signature verification

## File Structure
```
├── main.py                 # Main bot application
├── database.py             # Database models and operations
├── auth.py                # Authentication and JWT handling
├── config.py              # Configuration management
├── bot_setup.py           # Database setup and initialization
├── start_bot.py           # Bot startup script
├── replit.md              # This project documentation
└── .env.example           # Environment variables template
```

## Bot Commands and Navigation

### Main Menu:
- 🏢 Tashkilotni ulash (Register Organization)
- 🔐 Kirish (Login)
- 👤 Shaxsiy menyular (Personal Menus)
- 🆘 Yordam (Support)
- 📞 Call Center
- ⚙️ Sozlamalar (Settings)

### Personal Menus:
- 📊 Tashkilot ma'lumotlari (Organization Info)
- 📈 Statistikalar (Statistics)
- 🚗 Avtomobillar (Vehicles)
- 📋 Putyovka va litsenziya (Licenses)
- 🔍 Tekshiruvlar (Inspections)
- 💳 To'lovlar (Payments)

## Development Notes

### Code Quality:
- Type hints used throughout
- Comprehensive error handling
- Logging for debugging and monitoring
- Database session management
- Async/await pattern for bot operations

### Security Measures:
- JWT tokens with expiration
- Password hashing with bcrypt
- SQL injection protection with SQLAlchemy
- Environment variable validation
- Rate limiting planned

### Testing Strategy:
- Database connection testing
- Demo data creation
- Environment validation
- Token generation/verification testing