import asyncio
from datetime import datetime
import html
import logging
import os
import re
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message
import aiohttp

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_LINK = "https" + "://t.me/+F6eyOPWb_G45ZjAy"

# Кастомные эмодзи из вашего пака
EMOJI_FIRE = '<tg-emoji emoji-id="5407115095517999664">🔥</tg-emoji>'
EMOJI_BLUE = '<tg-emoji emoji-id="5407120343968034291">🔵</tg-emoji>'
EMOJI_GREEN = '<tg-emoji emoji-id="5451969805517078641">🟢</tg-emoji>'
EMOJI_RED = '<tg-emoji emoji-id="5240453489506685853">🔴</tg-emoji>'
EMOJI_DOWN = '<tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>'
EMOJI_HEART = '<tg-emoji emoji-id="5406617880039041893">🩵</tg-emoji>'
EMOJI_WHALE = "🐳"

logging.basicConfig(level=logging.INFO)
bot = Bot(
    token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()


def get_today_russian() -> str:
  months = {
      1: "ЯНВАРЯ",
      2: "ФЕВРАЛЯ",
      3: "МАРТА",
      4: "АПРЕЛЯ",
      5: "МАЯ",
      6: "ИЮНЯ",
      7: "ИЮЛЯ",
      8: "АВГУСТА",
      9: "СЕНТЯБРЯ",
      10: "ОКТЯБРЯ",
      11: "НОЯБРЯ",
      12: "ДЕКАБРЯ",
  }
  now = datetime.now()
  return f"{now.day} {months[now.month]}"


def number_to_emoji(num: int | str) -> str:
  # Первая цифра (с минусом): -0, -1, -2, -3, -4, -5, -6, -7, -8, -9, -10
  minus_map = {
      "0": '<tg-emoji emoji-id="5323673703546920764">0️⃣</tg-emoji>',
      "1": '<tg-emoji emoji-id="5321240140717268181">1️⃣</tg-emoji>',
      "2": '<tg-emoji emoji-id="5321077206837928521">2️⃣</tg-emoji>',
      "3": '<tg-emoji emoji-id="5321488583100506356">3️⃣</tg-emoji>',
      "4": '<tg-emoji emoji-id="5323397769078023545">4️⃣</tg-emoji>',
      "5": '<tg-emoji emoji-id="5321179298210557088">5️⃣</tg-emoji>',
      "6": '<tg-emoji emoji-id="5321319215360154668">6️⃣</tg-emoji>',
      "7": '<tg-emoji emoji-id="5321037220692403247">7️⃣</tg-emoji>',
      "8": '<tg-emoji emoji-id="5321420774156835140">8️⃣</tg-emoji>',
      "9": '<tg-emoji emoji-id="5321467907127942671">9️⃣</tg-emoji>',
      "10": '<tg-emoji emoji-id="5323400333173493793">🔟</tg-emoji>',
  }

  # Последующие цифры (без минуса): 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
  plain_map = {
      "0": '<tg-emoji emoji-id="5323619947736243772">0️⃣</tg-emoji>',
      "1": '<tg-emoji emoji-id="5321295661759506260">1️⃣</tg-emoji>',
      "2": '<tg-emoji emoji-id="5321364660409114021">2️⃣</tg-emoji>',
      "3": '<tg-emoji emoji-id="5323399534309580408">3️⃣</tg-emoji>',
      "4": '<tg-emoji emoji-id="5321248451478987568">4️⃣</tg-emoji>',
      "5": '<tg-emoji emoji-id="5323506324376427719">5️⃣</tg-emoji>',
      "6": '<tg-emoji emoji-id="5321194382135698013">6️⃣</tg-emoji>',
      "7": '<tg-emoji emoji-id="5323670542450991443">7️⃣</tg-emoji>',
      "8": '<tg-emoji emoji-id="5321027750289515040">8️⃣</tg-emoji>',
      "9": '<tg-emoji emoji-id="5323322491186228696">9️⃣</tg-emoji>',
  }

  num_str = str(num)

  if num_str == "10":
    return minus_map["10"]

  if len(num_str) == 1:
    return minus_map.get(num_str, num_str)

  first_digit = minus_map.get(num_str[0], num_str[0])
  rest_digits = "".join(plain_map.get(d, d) for d in num_str[1:])
  return f"{first_digit}{rest_digits}"


async def get_steam_game_info(
    session: aiohttp.ClientSession, app_id: str
) -> dict | None:
  proto = "https" + "://"
  host = "store." + "steampowered.com"
  url = f"{proto}{host}/api/appdetails?appids={app_id}&cc=kz&l=russian"

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
      )
  }
  try:
    async with session.get(url, headers=headers, timeout=15) as response:
      if response.status != 200:
        logging.error(f"Steam вернул статус {response.status} для ID {app_id}")
        return None
      data = await response.json()

      app_data = data.get(app_id, {})
      if not app_data.get("success"):
        logging.warning(f"Steam вернул success=False для ID {app_id}")
        return None

      info = app_data.get("data", {})
      title = info.get("name", f"App {app_id}")

      price_overview = info.get("price_overview", {})
      discount = price_overview.get("discount_percent", 0)

      return {
          "title": title,
          "discount": discount,
          "steam_url": f"{proto}{host}/app/{app_id}/",
      }
  except Exception as e:
    logging.error(f"Ошибка при запросе к Steam API для {app_id}: {e}")
    return None


@dp.message(CommandStart())
async def cmd_start(message: Message):
  await message.answer(
      "👋 <b>Привет! Отправь мне ссылки на игры с SteamDB или Steam.</b>\n\n"
      "• Обычная ссылка даст синий кружок\n"
      "• Добавь <code>+</code> после ссылки, чтобы поставить зеленый"
      " (рекордная скидка)"
  )


@dp.message(F.text)
async def handle_links(message: Message):
  pattern = r"https?://(?:steamdb\.info|store\.steampowered\.com)/app/(\d+)/?\S*(?:\s*(\+))?"
  matches = re.findall(pattern, message.text)

  if not matches:
    await message.answer(
        "❌ Не нашел в сообщении ссылок на игры Steam или SteamDB."
    )
    return

  wait_msg = await message.answer("⏳ Собираю данные из Steam...")

  game_lines = []
  async with aiohttp.ClientSession() as session:
    for app_id, plus_sign in matches:
      info = await get_steam_game_info(session, app_id)

      if info:
        circle = EMOJI_GREEN if plus_sign == "+" else EMOJI_BLUE
        safe_title = html.escape(info["title"])
        discount_emoji = number_to_emoji(info["discount"])

        line = f'{circle} <a href="{info["steam_url"]}"><b>{safe_title}</b></a> {discount_emoji}'
        game_lines.append(line)
      else:
        game_lines.append(f"❌ Ошибка загрузки игры с ID {app_id}")

  games_block = "\n".join(game_lines)
  today_date = get_today_russian()

  post_text = (
      f"{EMOJI_FIRE}<b>ЛУЧШИЕ СКИДКИ НА {today_date} / ПОДБОРКА</b>\n\n"
      f"{EMOJI_DOWN}<b>Кликай, чтобы открыть:</b>\n"
      f"<blockquote>{games_block}\n\n"
      "<i><b>Обозначения:</b>\n"
      f"{EMOJI_GREEN} — Рекордная скидка\n"
      f"{EMOJI_BLUE} — Обычная скидка</i></blockquote>\n\n"
      "<i>В подборке только <b>новые</b> скидки!</i>\n\n"
      f"<b><i>{EMOJI_HEART} — Норм\n"
      f"{EMOJI_WHALE} — Хрень</i></b>\n\n"
      f'{EMOJI_RED} <a href="{CHANNEL_LINK}"><b>STEAM | СКИДКИ —'
      " Подписаться</b></a>"
  )

  await wait_msg.edit_text(post_text, disable_web_page_preview=True)


async def main():
  print("Бот успешно запущен!")
  await dp.start_polling(bot)


if __name__ == "__main__":
  asyncio.run(main())

