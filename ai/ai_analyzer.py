"""
ai/ai_analyzer.py
اتصال واقعی به API Astra برای تحلیل‌های عمیق
"""

import os
import logging
import httpx  # برای ارسال درخواست‌های HTTP به من

logger = logging.getLogger(__name__)

# این کلید باید در فایل .env شما باشد
ASTRA_API_KEY = os.getenv("ASTRA_API_KEY", "")
ASTRA_API_URL = "https://api.gapgpt.ir/v1/chat/completions" # آدرس فرضی API من

class AstraAnalyzer:
    def __init__(self):
        self.api_key = ASTRA_API_KEY
        if not self.api_key:
            logger.warning("⚠️ هشدار: ASTRA_API_KEY یافت نشد. ربات در حالت شبیه‌سازی است.")

    async def analyze_gem(self, token_data: dict) -> dict:
        """ارسال داده‌ها به Astra و دریافت تحلیل واقعی"""
        
        if not self.api_key:
            return self._get_mock_response(token_data)

        try:
            # ساختن دستور (Prompt) برای من
            prompt = (
                f"You are an expert crypto analyst. Analyze this data from an exchange: {token_data}. "
                "Provide a JSON response with: 'score' (0-100), 'verdict' (BUY/HOLD/SELL), "
                "'reasoning' (short explanation), and 'risk_level' (Low/Medium/High)."
            )

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    ASTRA_API_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "astra-6.3",
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": { "type": "json_object" } # درخواست خروجی به صورت JSON
                    },
                    timeout=30.0
                )

                if response.status_code == 200:
                    result = response.json()
                    # استخراج محتوای JSON از پاسخ من
                    return result['choices'][0]['message']['content']
                else:
                    logger.error(f"خطای API Astra: {response.status_code} - {response.text}")
                    return self._get_mock_response(token_data)

        except Exception as e:
            logger.error(f"خطا در ارتباط با Astra: {e}")
            return self._get_mock_response(token_data)

    def _get_mock_response(self, token_data: dict) -> dict:
        """اگر کلید نداشتید، برای اینکه ربات کرش نکند، یک پاسخ فرضی برمی‌گرداند"""
        return {
            "score": 50,
            "verdict": "NEUTRAL",
            "reasoning": "API Key missing. Using mock data.",
            "risk_level": "Unknown"
        }

analyzer = AstraAnalyzer()

async def ai_deep_analyze(data: dict):
    return await analyzer.analyze_gem(data)

  
