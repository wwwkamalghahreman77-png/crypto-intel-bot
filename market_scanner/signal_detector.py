import logging
from typing import List, Dict, Any
from datetime import datetime

# وارد کردن ماژول‌های موجود در پروژه شما
from analysis.confluence import run_confluence_analysis
from ai.ai_analyzer import ai_deep_analyze
# نام درست تابع را اینجا اصلاح کردم:
from database.db import add_signal_to_db 

logger = logging.getLogger(__name__)

class SignalDetector:
    def __init__(self, exchange_client):
        self.exchange = exchange_client

    async def detect_signals(self) -> List[Dict[str, Any]]:
        detected_signals = []
        
        try:
            logger.info("در حال دریافت لیست نمادها از صرافی...")
            symbols = await self.exchange.get_active_symbols()

            for symbol in symbols:
                technical_result = await run_confluence_analysis(symbol)

                if technical_result and technical_result.get("is_signal"):
                    logger.info(f"سیگنال تکنیکال یافت شد برای {symbol}. در حال تحلیل با Astra...")

                    # تحلیل هوشمند
                    ai_analysis = await ai_deep_analyze(technical_result)

                    # ترکیب داده‌ها
                    final_signal = {
                        "symbol": symbol,
                        "timestamp": datetime.now().isoformat(),
                        "tech_score": technical_result.get("score"),
                        "ai_verdict": ai_analysis.get("verdict"),
                        "ai_reasoning": ai_analysis.get("reasoning"),
                        "ai_score": ai_analysis.get("score"),
                        "risk": ai_analysis.get("risk_level", "Unknown"),
                        "raw_data": technical_result 
                    }

                    # ذخیره در دیتابیس با استفاده از نام صحیح تابع
                    try:
                        await add_signal_to_db(final_signal)
                    except Exception as db_err:
                        logger.error(f"خطا در ذخیره در دیتابیس: {db_err}")

                    detected_signals.append(final_signal)
                    logger.info(f"✅ سیگنال کامل شده برای {symbol} آماده است.")

        except Exception as e:
            logger.error(f"خطا در فرآیند تشخیص سیگنال: {e}")

        return detected_signals

if __name__ == "__main__":
    print("SignalDetector آماده است.")
