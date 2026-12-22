import os, json, asyncio, datetime
from zoneinfo import ZoneInfo
from telegram import Bot

TOKEN = os.environ["BOT_TOKEN"].strip()
CHAT_ID = int(
    os.environ["CHAT_ID"].strip()
    .replace("−", "-").replace("–", "-").replace("—", "-")
    .replace('"', "").replace("'", "")
)

START_DATE = datetime.date(2026, 12, 23)   # jis din se Day 1 shuru
DAYS_IN_CYCLE = 7                          # ek hafta
SESSIONS = DAYS_IN_CYCLE * 2               # 14 quiz (subah + shaam)


def cut(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


async def main():
    with open("questions.json", encoding="utf-8") as f:
        qs = json.load(f)
    total = len(qs)

    now = datetime.datetime.now(ZoneInfo("Asia/Kolkata"))
    manual = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
    hour = now.hour

    # Subah (5 se 12) ya shaam (16 se 23) ka quiz pehchano
    if 5 <= hour < 12:
        part = 0
    elif 16 <= hour < 23:
        part = 1
    elif manual:
        part = 0            # test ke liye subah wala quiz
    else:
        print("Abhi quiz ka time nahi hai. Exit.")
        return

    if now.date() < START_DATE and not manual:
        print("Quiz abhi shuru nahi hua. Exit.")
        return

    day = max((now.date() - START_DATE).days, 0)
    week_no = day // DAYS_IN_CYCLE + 1
    day_in_week = day % DAYS_IN_CYCLE
    session = day_in_week * 2 + part

    # Poore hafte me saare questions barabar bat jate hain
    begin = total * session // SESSIONS
    end = total * (session + 1) // SESSIONS
    batch = qs[begin:end]
    count = len(batch)

    label = "Subah" if part == 0 else "Shaam"
    bot = Bot(TOKEN)
    await bot.send_message(
        CHAT_ID,
        f"📚 Week {week_no} | Day {day_in_week + 1}/7 | {label} ka Quiz\n"
        f"Aaj ke is quiz me {count} questions (Q{begin + 1} se Q{end}, total {total}). All the best 💪",
    )

    for i, item in enumerate(batch, 1):
        await bot.send_poll(
            chat_id=CHAT_ID,
            question=cut(f"Q{begin + i}/{total}. {item['q']}", 300),
            options=[cut(o, 100) for o in item["options"]],
            type="quiz",
            correct_option_id=item["answer"],
            explanation=cut(item.get("explain", ""), 200) or None,
            is_anonymous=True,
        )
        await asyncio.sleep(3)


asyncio.run(main())
