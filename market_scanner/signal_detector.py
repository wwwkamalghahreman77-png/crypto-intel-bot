import logging
from typing import List, Dict, Any
from datetime import datetime

# وارد کردن ماژول‌های موجود در پروژه شما
from analysis.confluence import run_confluence_analysis
from ai.ai_analyzer import ai_deep_analyze
from database.db import save_signal  # فرض بر این است که این تابع در db.py شما وجود دارد

logger = logging.getLogger(__name__)

class SignalDetector:
    def __init__(self, exchange_client):
        """
        exchange_client: شیء اتصال به صرافی توبیت
        """
        self.exchange = exchange_client

    async def detect_signals(self) -> List[Dict[str, Any]]:
        """
        اسکن بازار، تشخیص سیگنال تکنیکال و تحلیل هوشمند با Astra
        """
        detected_signals = []
        
        try:
            # ۱. دریافت لیست نمادها از صرافی (توبیت)
            logger.info("در حال دریافت لیست نمادها از صرافی...")
            symbols = await self.exchange.get_active_symbols()

            for symbol in symbols:
                # ۲. اجرای تحلیل تکنیکال (Confluence) که قبلاً داشتید
                # این بخش داده‌های خام تکنیکال را می‌گیرد
                technical_result = await run_confluence_analysis(symbol)

                if technical_result and technical_result.get("is_signal"):
                    logger.info(f"سیگنال تکنیکال یافت شد برای {symbol}. در حال ارسال به Astra...")

                    # ۳. مرحله جدید: ارسال داده‌های تکنیکال به Astra برای تحلیل عمیق
                    # ما داده‌های technical_result را به هوش مصنوعی می‌دهیم
                    ai_analysis = await ai_deep_analyze(technical_result)

                    # ۴. ترکیب سیگنال تکنیکال و تحلیل هوش مصنوعی
                    final_signal = {
                        "symbol": symbol,
                        "timestamp": datetime.now().isoformat(),
                        "tech_score": technical_result.get("score"),
                        "ai_verdict": ai_analysis.get("verdict"),
                        "ai_reasoning": ai_analysis.get("reasoning"),
                        "ai_score": ai_analysis.get("score"),
                        "risk": ai_analysis.get("risk_level", "Unknown"),
                        "raw_data": technical_result # برای ذخیره در دیتابیس
                    }

                    # ۵. ذخیره در دیتابیس (اگر تابع شما وجود داشته باشد)
                    try:
                        await save_signal(final_signal)
                    except Exception as db_err:
                        logger.error(f"خطا در ذخیره در دیتابیس: {db_err}")

                    detected_signals.append(final_signal)
                    logger.info(f"✅ سیگنال کامل شده برای {symbol} آماده ارسال است.")

        except Exception as e:
            logger.error(f"خطا در فرآیند تشخیص سیگنال: {e}")

        return detected_signals

# این کلاس برای تست در محیط لوکال یا Replit است
if __name__ == "__main__":
    print("ماژول SignalDetector آماده است. برای اجرا نیاز به اتصال به صرافی و تلگرام دارد.")
