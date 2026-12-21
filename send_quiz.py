import os, json, asyncio, datetime
from zoneinfo import ZoneInfo
from telegram import Bot

TOKEN = os.environ["BOT_TOKEN"].strip()

# CHAT_ID ko saaf karke number banata hai (space, quotes, galat dash hata deta hai)
RAW_CHAT_ID = os.environ.get("CHAT_ID", "")
print(
    "CHAT_ID length:", len(RAW_CHAT_ID),
    "| starts with minus:", RAW_CHAT_ID.strip().startswith("-"),
    "| only digits after minus:", RAW_CHAT_ID.strip().lstrip("-").isdigit(),
)
CLEAN_CHAT_ID = (
    RAW_CHAT_ID.strip()
    .replace("−", "-")
    .replace("–", "-")
    .replace("—", "-")
    .replace('"', "")
    .replace("'", "")
)
CHAT_ID = int(CLEAN_CHAT_ID)

START_DATE = datetime.date(2026, 12, 18)   # jis din se Day 1 shuru
PER_DAY = 10


def cut(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


async def main():
    with open("questions.json", encoding="utf-8") as f:
        qs = json.load(f)

    today = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).date()
    day = max((today - START_DATE).days, 0)
    start = (day * PER_DAY) % len(qs)
    todays = [qs[(start + i) % len(qs)] for i in range(PER_DAY)]

    bot = Bot(TOKEN)
    await bot.send_message(
        CHAT_ID, f"📚 Day {day + 1} Quiz shuru! Total {PER_DAY} questions. All the best 💪"
    )

    for i, item in enumerate(todays, 1):
        await bot.send_poll(
            chat_id=CHAT_ID,
            question=cut(f"Q{i}. {item['q']}", 300),
            options=[cut(o, 100) for o in item["options"]],
            type="quiz",
            correct_option_id=item["answer"],
            explanation=cut(item.get("explain", ""), 200) or None,
            is_anonymous=True,
        )
        await asyncio.sleep(3)


asyncio.run(main())
