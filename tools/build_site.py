# -*- coding: utf-8 -*-
"""
Сборка сайта fatumon.com (версия 2, 15.12.2026 — решение Ивана: два продукта, игра и Трейдер).

Запуск (из C:\\claude\\token\\site):
    python -I tools/build_site.py [--effective 2026-12-16]

ВНИМАНИЕ (17.12.2026): сборщик отстаёт от ручных правок HTML и i18n от 16–17.12 (возраст 13+, страница удаления
аккаунта и др.). Не запускать без сверки: перезапись вернёт старые тексты. Пишет в docs/ (папка публикации).

Пишет в docs/: index.html, games/, trader/, about/, contact/, delete-account/, terms/ (+ terms/<язык>/),
privacy/ (+ privacy/<язык>/), 404.html, i18n/en.json, i18n/ru.json.
Тексты страниц — словарь T ниже (английский — в HTML, русский — в i18n/ru.json; переключатель EN | RU).
Условия и Политика — C:\\claude\\token\\docs\\legal\\site-v1\\<doc>.<lang>.md (английская версия главная), по странице на язык.
Прежняя версия сайта (до 15.12.2026) хранится в архиве вне этой ветки.
"""
import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent      # корень репозитория fatumon-site
# 17.12.2026: публикуется только папка docs/ (GitHub Pages → Branch main, folder /docs). tools/ и README — вне неё.
SITE = REPO / "docs"
# исходники Условий и Политики — вне опубликованной папки (иначе .md с {effective} видны на сайте)
LEGAL_SRC = REPO.parent / "docs" / "legal" / "site-v1"
PLAY_URL = "https://play.fatumon.com/"
BOT_URL = "https://t.me/fatumon_bot"
MAIL = "support@fatumon.com"
OPERATOR = "Lisarium Technologies Limited"
YEAR = 2026

# языки Условий и Политики (= языки игры); имя — на самом языке
LEGAL_LANGS = [("en", "English"), ("ru", "Русский"), ("he", "עברית"), ("es", "Español"), ("pt-BR", "Português (Brasil)"),
               ("tr", "Türkçe"), ("id", "Bahasa Indonesia"), ("vi", "Tiếng Việt"), ("hi", "हिन्दी"), ("fa", "فارسی"), ("ar", "العربية")]
RTL = {"he", "fa", "ar"}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
}

# ---------------------------------------------------------------------------------------------------------------
# Тексты: ключ → (английский, русский)
# ---------------------------------------------------------------------------------------------------------------
T = {
    # общее
    "common.nav.label": ("Main navigation", "Основная навигация"),
    "common.nav.home": ("Home", "Главная"),
    "common.nav.games": ("Game", "Игра"),
    "common.nav.trader": ("Trader", "Трейдер"),
    "common.nav.about": ("About", "О нас"),
    "common.nav.contact": ("Contact", "Контакты"),
    "common.lang.label": ("Language", "Язык"),
    "common.burger": ("Menu", "Меню"),
    "common.og.alt": ("Fatumon logo", "Логотип Fatumon"),
    "common.mascot.alt": ("Fatumon mascot — a green candle with eyes", "Маскот Fatumon — зелёная свеча с глазами"),
    "common.footer.terms": ("Terms of Use", "Условия использования"),
    "common.footer.privacy": ("Privacy Policy", "Политика конфиденциальности"),
    "common.footer.delete": ("Delete account", "Удаление аккаунта"),
    "common.footer.contact": ("Contact", "Контакты"),
    "common.footer.copy": (f"© {YEAR} {OPERATOR} · Fatumon", f"© {YEAR} {OPERATOR} · Fatumon"),
    "common.footer.disclaimer": ("Fatumon games are for entertainment; in-game currency has no cash value. "
                                 "Fatumon Trader is an educational tool and is not financial advice.",
                                 "Игры Fatumon — для развлечения; игровая валюта не имеет денежной стоимости. "
                                 "Fatumon Trader — обучающий инструмент, не финансовый совет."),
    "common.play": ("Play now", "Играть"),
    "common.soon": ("In development", "В разработке"),
    "common.now": ("Available now", "Уже работает"),

    # главная
    "home.title": ("Fatumon — candle hero games and a chart explainer", "Fatumon — игры с героями-свечами и объяснение графиков"),
    "home.meta": ("Fatumon makes two things: quick games with candle heroes, playable now in Telegram, "
                  "and Fatumon Trader, an app that explains price charts in plain words.",
                  "Fatumon делает две вещи: быстрые игры с героями-свечами, в которые уже можно играть в Telegram, "
                  "и Fatumon Trader — приложение, которое объясняет графики цен простыми словами."),
    "home.hero.tag": ("// FATUMON", "// FATUMON"),
    "home.hero.title": ("Candle heroes, quick games and charts made clear.", "Герои-свечи, быстрые игры и понятные графики."),
    "home.hero.lead": ("Fatumon makes two things. Games with candle heroes — play them now in Telegram. "
                       "And Trader — an app that explains any price chart in plain words. Coming soon.",
                       "Fatumon делает две вещи. Игры с героями-свечами — в них можно играть уже сейчас, в Telegram. "
                       "И Трейдер — приложение, которое объясняет любой график цены простыми словами. Скоро."),
    "home.hero.trader": ("About Trader", "О Трейдере"),
    "home.game.title": ("Fatumon Games", "Игры Fatumon"),
    "home.game.text": ("20+ quick games with candle heroes: arcade, puzzles, IQ challenges and the big Siege. "
                       "Free to play in Telegram. Mobile apps are in preparation.",
                       "20+ быстрых игр с героями-свечами: аркады, головоломки, IQ-испытания и большая «Осада». "
                       "Бесплатно, в Telegram. Мобильные приложения готовятся."),
    "home.game.more": ("All about the game →", "Всё об игре →"),
    "home.trader.title": ("Fatumon Trader", "Fatumon Trader"),
    "home.trader.text": ("Send a chart of stocks, gold or commodities and get a clear explanation "
                         "with a marked-up picture: trend, key levels, candle patterns. For learning, not financial advice.",
                         "Пришлите график акций, золота или сырья и получите понятное объяснение "
                         "с размеченной картинкой: тренд, важные уровни, свечные фигуры. Для обучения, не финансовый совет."),
    "home.trader.more": ("What Trader will do →", "Что будет уметь Трейдер →"),

    # игра
    "games.title": ("Fatumon Games — candle heroes in Telegram", "Игры Fatumon — герои-свечи в Telegram"),
    "games.meta": ("20+ quick games with candle heroes: arcade, puzzles, IQ challenges and the Siege. "
                   "Free to play in Telegram at play.fatumon.com.",
                   "20+ быстрых игр с героями-свечами: аркады, головоломки, IQ-испытания и «Осада». "
                   "Бесплатно в Telegram, play.fatumon.com."),
    "games.tag": ("// GAME", "// ИГРА"),
    "games.h1": ("Fatumon Games", "Игры Fatumon"),
    "games.lead": ("Short levels, bright candle heroes and a new goal every day. Open the game in Telegram and play in seconds — "
                   "no download needed.",
                   "Короткие уровни, яркие герои-свечи и новая цель каждый день. Откройте игру в Telegram и играйте через "
                   "несколько секунд — ничего скачивать не нужно."),
    "games.bot": ("Open in Telegram", "Открыть в Telegram"),
    "games.list.title": ("Some of the games", "Некоторые игры"),
    "games.g.siege": ("Fatumon against waves of bears: survive, pick skills, grow stronger.",
                      "Фатумон против волн медведей: выживай, выбирай навыки, становись сильнее."),
    "games.g.runner3d": ("Run along three lanes, dodge bears and collect sparks.", "Беги по трём дорожкам, уклоняйся от медведей, собирай искры."),
    "games.g.jetpack": ("A candle with a jetpack: hold your height and fly past obstacles.", "Свеча с реактивным ранцем: держи высоту и облетай препятствия."),
    "games.g.sling": ("Launch the candle from a slingshot and knock down the walls.", "Запускай свечу из рогатки и сноси стены."),
    "games.g.rhythm": ("Candles fall to the beat — tap right on the rhythm.", "Свечи падают в такт музыке — касайся точно в ритм."),
    "games.g.iqblocks": ("Place the pieces, clear the lines and see your IQ after each level.", "Расставляй фигуры, очищай ряды и смотри свой IQ после уровня."),
    "games.g.match": ("Match three with rockets, bombs and rainbows.", "Три в ряд с ракетами, бомбами и радугой."),
    "games.g.merge": ("Merge matching pieces to complete orders.", "Сливай одинаковые фигуры и собирай заказы."),
    "games.g.sort": ("Sort the candles into tubes: one color per tube.", "Разложи свечи по колбам: в каждой — один цвет."),
    "games.g.tiles": ("Match tiles in threes until the board is clear.", "Собирай по три одинаковые плитки, пока поле не опустеет."),
    "games.g.defense": ("Place candle defenders against waves of bears.", "Расставляй свечей-защитников против волн медведей."),
    "games.g.climb": ("Drive a candle car over hills: gas, brake, fuel.", "Веди машинку-свечу по холмам: газ, тормоз, топливо."),
    "games.f.title": ("Every day in the game", "Каждый день в игре"),
    "games.f.daily": ("A daily gift that grows over 7 days in a row.", "Ежедневный подарок, который растёт 7 дней подряд."),
    "games.f.cards": ("A collection of candle hero cards — each one teaches a chart pattern.", "Коллекция карточек героев-свечей — каждая учит одной фигуре графика."),
    "games.f.friends": ("Invite friends and compare results in the rating.", "Приглашайте друзей и сравнивайте результаты в рейтинге."),
    "games.f.fair": ("Free to play. In-game currency has no cash value and cannot be withdrawn.",
                     "Играть бесплатно. Игровая валюта не имеет денежной стоимости, её нельзя вывести."),

    # трейдер
    "trader.title": ("Fatumon Trader — charts explained in plain words", "Fatumon Trader — графики простыми словами"),
    "trader.meta": ("Fatumon Trader is an app in development: send a price chart and get a clear explanation with a marked-up picture. "
                    "Educational, not financial advice.",
                    "Fatumon Trader — приложение в разработке: пришлите график цены и получите понятное объяснение с размеченной картинкой. "
                    "Для обучения, не финансовый совет."),
    "trader.tag": ("// TRADER · IN DEVELOPMENT", "// ТРЕЙДЕР · В РАЗРАБОТКЕ"),
    "trader.h1": ("Fatumon Trader", "Fatumon Trader"),
    "trader.lead": ("An app that reads price charts with you. Stocks, gold, commodities — send a chart and get a clear "
                    "explanation of what it shows, with a picture where everything is marked.",
                    "Приложение, которое читает графики цен вместе с вами. Акции, золото, сырьё — пришлите график "
                    "и получите понятное объяснение, что на нём видно, с картинкой, где всё отмечено."),
    "trader.art.alt": ("A price chart with a marked trend line and levels", "График цены с отмеченной линией тренда и уровнями"),
    "trader.how.title": ("How it will work", "Как это будет работать"),
    "trader.how.s1.title": ("Send a chart", "Пришлите график"),
    "trader.how.s1.text": ("A screenshot from any app or website, or pick a market in Trader.", "Снимок экрана из любого приложения или сайта — или выберите рынок прямо в Трейдере."),
    "trader.how.s2.title": ("Trader reads it", "Трейдер его читает"),
    "trader.how.s2.text": ("Trend, support and resistance levels, candle patterns, volume.", "Тренд, уровни поддержки и сопротивления, свечные фигуры, объём."),
    "trader.how.s3.title": ("You get an explanation", "Вы получаете объяснение"),
    "trader.how.s3.text": ("Plain words and a marked-up picture of the same chart.", "Простыми словами и картинкой того же графика с разметкой."),
    "trader.not.title": ("What Trader will not do", "Чего Трейдер делать не будет"),
    "trader.not.1": ("It will not tell you to buy or sell anything.", "Не будет говорить, что покупать или продавать."),
    "trader.not.2": ("It will not promise results or predict prices.", "Не будет обещать результат и предсказывать цены."),
    "trader.not.3": ("It will not hold or manage your money.", "Не будет хранить ваши деньги и управлять ими."),
    "trader.status": ("Trader is in development. There is no release date yet — follow the game to hear about it first.",
                      "Трейдер в разработке. Даты выхода пока нет — следите за игрой, чтобы узнать первыми."),
    "trader.disclaimer": ("Fatumon Trader is an educational tool. It is not financial, investment or trading advice. "
                          "Decisions you make are your own.",
                          "Fatumon Trader — обучающий инструмент. Это не финансовый, инвестиционный или торговый совет. "
                          "Решения вы принимаете сами."),

    # о нас
    "about.title": ("About Fatumon", "О Fatumon"),
    "about.meta": ("Fatumon is a small independent team making casual games with candle heroes and an app that explains charts.",
                   "Fatumon — небольшая независимая команда: казуальные игры с героями-свечами и приложение, которое объясняет графики."),
    "about.tag": ("// ABOUT", "// О НАС"),
    "about.h1": ("About Fatumon", "О Fatumon"),
    "about.lead": ("We are a small independent team. We make casual games with candle heroes and tools that make price charts easier to understand.",
                   "Мы — небольшая независимая команда. Делаем казуальные игры с героями-свечами и инструменты, с которыми графики цен проще понять."),
    "about.p1.title": ("Why candles", "Почему свечи"),
    "about.p1.text": ("A candle is the basic shape of every price chart. We turned it into a hero: green and red candles run, jump, "
                      "defend and solve puzzles. While playing, you start recognising chart patterns without any lessons.",
                      "Свеча — основная фигура любого графика цены. Мы сделали её героем: зелёные и красные свечи бегают, прыгают, "
                      "защищаются и решают головоломки. Играя, начинаешь узнавать фигуры графика без всяких уроков."),
    "about.p2.title": ("How we work", "Как мы работаем"),
    "about.l1": ("Games are free to play; in-game currency has no cash value.", "В игры можно играть бесплатно; игровая валюта не имеет денежной стоимости."),
    "about.l2": ("We collect only what the game needs and use no third-party trackers.", "Собираем только то, что нужно игре, и не используем сторонние трекеры."),
    "about.l3": ("Every level is tested by a bot before players see it.", "Каждый уровень проверяет бот, прежде чем его увидят игроки."),
    "about.p3.title": ("Company", "Компания"),
    "about.p3.text": (f"Fatumon is operated by {OPERATOR}.", f"Оператор Fatumon — {OPERATOR}."),

    # контакты
    "contact.title": ("Contact Fatumon", "Контакты Fatumon"),
    "contact.meta": ("How to reach the Fatumon team: support email and the game bot in Telegram.", "Как связаться с командой Fatumon: почта поддержки и бот игры в Telegram."),
    "contact.tag": ("// CONTACT", "// КОНТАКТЫ"),
    "contact.h1": ("Contact", "Контакты"),
    "contact.mail.label": ("Support and privacy", "Поддержка и персональные данные"),
    "contact.mail.text": ("Questions about the game, your account or your data. We answer within a few days.",
                          "Вопросы об игре, аккаунте и данных. Отвечаем в течение нескольких дней."),
    "contact.bot.label": ("Game bot in Telegram", "Бот игры в Telegram"),
    "contact.bot.text": ("Open the game, read the rules, change the language.", "Открыть игру, прочитать правила, сменить язык."),
    "contact.delete": ("How to delete your account →", "Как удалить аккаунт →"),

    # удаление аккаунта
    "delete.title": ("Delete your Fatumon account", "Удаление аккаунта Fatumon"),
    "delete.meta": ("How to delete your Fatumon account and data, what is deleted and how long it takes.",
                    "Как удалить аккаунт Fatumon и данные: что удаляется и сколько это занимает."),
    "delete.tag": ("// ACCOUNT", "// АККАУНТ"),
    "delete.h1": ("Delete your account", "Удаление аккаунта"),
    "delete.lead": ("You can ask us to delete your Fatumon account and all data linked to it at any time.",
                    "Вы можете попросить удалить аккаунт Fatumon и все связанные с ним данные — когда захотите."),
    "delete.how.title": ("How to ask", "Как попросить"),
    "delete.how.1": (f"Write to {MAIL} with the subject “Delete my account”.", f"Напишите на {MAIL} с темой письма «Delete my account»."),
    "delete.how.2": ("Include your Telegram username or the name you use in the game, so we can find the account.",
                     "Укажите имя пользователя Telegram или имя в игре, чтобы мы нашли аккаунт."),
    "delete.how.3": ("We may ask you to confirm the request from your Telegram account through the game bot.",
                     "Мы можем попросить подтвердить запрос из вашего аккаунта Telegram через бота игры."),
    "delete.what.title": ("What is deleted", "Что удаляется"),
    "delete.what.1": ("Your profile: Telegram ID, name, username, language.", "Профиль: идентификатор Telegram, имя, имя пользователя, язык."),
    "delete.what.2": ("Game progress, levels, stars, in-game currency and items, cards, rating positions.",
                      "Прогресс, уровни, звёзды, игровая валюта и предметы, карточки, места в рейтингах."),
    "delete.what.3": ("Your friends list and invitation records.", "Список друзей и записи о приглашениях."),
    "delete.what.4": ("Usage records linked to your account.", "Записи об использовании, связанные с аккаунтом."),
    "delete.when.title": ("When", "Сроки"),
    "delete.when.text": ("We delete the account within 30 days of the request and confirm by email. Backup copies are replaced "
                         "on a rolling basis after that. Statistics that cannot identify you may be kept. "
                         "Deletion cannot be undone: progress and in-game currency are lost.",
                         "Мы удаляем аккаунт в течение 30 дней после запроса и подтверждаем по почте. Резервные копии после этого "
                         "заменяются по очереди. Обезличенная статистика, по которой вас нельзя узнать, может сохраниться. "
                         "Удаление нельзя отменить: прогресс и игровая валюта пропадут."),

    # 404
    "notfound.title": ("Page not found — Fatumon", "Страница не найдена — Fatumon"),
    "notfound.h1": ("Page not found", "Страница не найдена"),
    "notfound.text": ("This page does not exist or has moved.", "Такой страницы нет или она переехала."),
    "notfound.home": ("To the home page", "На главную"),

    # юридические страницы (шапка)
    "legal.langs": ("Other languages:", "Другие языки:"),
}

GAMES = ["siege", "runner3d", "jetpack", "sling", "rhythm", "iqblocks", "match", "merge", "sort", "tiles", "defense", "climb"]
GAME_NAMES = {"siege": "Candle Siege", "runner3d": "Candle Rush 3D", "jetpack": "Candle Jet", "sling": "Candle Sling",
              "rhythm": "Candle Beat", "iqblocks": "Fatumon IQ", "match": "Fatumon Match", "merge": "Fatumon Merge",
              "sort": "Candle Sort", "tiles": "Fatumon Tiles", "defense": "Chart Defense", "climb": "Chart Climb"}

MASCOT = """<svg id="mascot" viewBox="0 0 200 240" role="img" aria-label="Fatumon mascot — a green candle with eyes" data-i18n-attr="aria-label:common.mascot.alt">
  <defs>
    <linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4ADE80"/><stop offset=".6" stop-color="#22C55E"/><stop offset="1" stop-color="#15803D"/></linearGradient>
    <linearGradient id="mw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4ADE80" stop-opacity=".2"/><stop offset=".5" stop-color="#4ADE80"/><stop offset="1" stop-color="#4ADE80" stop-opacity=".2"/></linearGradient>
    <filter id="mglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
  </defs>
  <rect x="62" y="66" width="76" height="110" rx="16" fill="url(#mg)" opacity=".55" filter="url(#mglow)"/>
  <rect x="97" y="14" width="6" height="56" rx="3" fill="url(#mw)"/>
  <rect x="97" y="172" width="6" height="56" rx="3" fill="url(#mw)"/>
  <rect x="62" y="66" width="76" height="110" rx="16" fill="url(#mg)"/>
  <rect x="70" y="74" width="60" height="18" rx="9" fill="#BBF7D0" opacity=".35"/>
  <g class="eye"><circle cx="85" cy="116" r="10" fill="#fff"/><g class="pupil"><circle cx="85" cy="116" r="4.6" fill="#052e16"/><circle cx="86.8" cy="114" r="1.4" fill="#fff"/></g></g>
  <g class="eye"><circle cx="115" cy="116" r="10" fill="#fff"/><g class="pupil"><circle cx="115" cy="116" r="4.6" fill="#052e16"/><circle cx="116.8" cy="114" r="1.4" fill="#fff"/></g></g>
  <path d="M92 140 q8 6 16 0" fill="none" stroke="#052e16" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>
</svg>"""


TRADER_ART = """<svg class="trader-art" viewBox="0 0 520 240" role="img" aria-label="A price chart with a marked trend line and levels" data-i18n-attr="aria-label:trader.art.alt">
  <line x1="20" y1="62" x2="500" y2="62" stroke="#F472B6" stroke-width="1.5" stroke-dasharray="6 6" opacity=".8"/>
  <line x1="20" y1="186" x2="500" y2="186" stroke="#4ADE80" stroke-width="1.5" stroke-dasharray="6 6" opacity=".8"/>
  <line x1="40" y1="190" x2="470" y2="78" stroke="#E0BF88" stroke-width="2" opacity=".9"/>
  <g stroke-width="2">
    <g stroke="#EF4444" fill="#EF4444"><line x1="60" y1="150" x2="60" y2="196"/><rect x="53" y="160" width="14" height="26" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="95" y1="140" x2="95" y2="192"/><rect x="88" y="150" width="14" height="32" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="130" y1="126" x2="130" y2="170"/><rect x="123" y="134" width="14" height="28" rx="2"/></g>
    <g stroke="#EF4444" fill="#EF4444"><line x1="165" y1="128" x2="165" y2="176"/><rect x="158" y="138" width="14" height="24" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="200" y1="112" x2="200" y2="166"/><rect x="193" y="120" width="14" height="36" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="235" y1="98" x2="235" y2="140"/><rect x="228" y="104" width="14" height="28" rx="2"/></g>
    <g stroke="#EF4444" fill="#EF4444"><line x1="270" y1="100" x2="270" y2="150"/><rect x="263" y="108" width="14" height="30" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="305" y1="86" x2="305" y2="138"/><rect x="298" y="94" width="14" height="36" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="340" y1="70" x2="340" y2="118"/><rect x="333" y="78" width="14" height="30" rx="2"/></g>
    <g stroke="#EF4444" fill="#EF4444"><line x1="375" y1="60" x2="375" y2="112"/><rect x="368" y="68" width="14" height="30" rx="2"/></g>
    <g stroke="#22C55E" fill="#22C55E"><line x1="410" y1="64" x2="410" y2="108"/><rect x="403" y="72" width="14" height="26" rx="2"/></g>
  </g>
  <circle cx="375" cy="66" r="18" fill="none" stroke="#E0BF88" stroke-width="2"/>
  <g font-family="JetBrains Mono, monospace" font-size="12" font-weight="600">
    <text x="24" y="54" fill="#F472B6">resistance</text><text x="24" y="206" fill="#4ADE80">support</text><text x="398" y="40" fill="#E0BF88">pattern</text>
  </g>
</svg>"""


def e(s):
    return html.escape(s, quote=True)


def tx(key, tag="span", cls=None, attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}"{attrs}>{e(T[key][0])}</{tag}>'


def page(path, title_key, meta_key, body, nav=None, depth=0, lang="en", dir_="ltr", extra_head="", chrome_i18n=True, noindex=False):
    """path — папка страницы ('' для главной), depth — сколько уровней от корня."""
    r = "../" * depth
    url = "https://fatumon.com/" + (path + "/" if path else "")
    title = T[title_key][0] if title_key in T else title_key
    meta = T[meta_key][0] if meta_key in T else meta_key
    ti = f' data-i18n="{title_key}"' if title_key in T else ""
    mi = (lambda a: f' data-i18n-attr="content:{meta_key}"') if meta_key in T else (lambda a: "")
    navs = [("", "home"), ("games/", "games"), ("trader/", "trader"), ("about/", "about"), ("contact/", "contact")]
    nav_html = "\n      ".join(f'<a href="{r}{h or "./"}" data-nav="{k}" data-i18n="common.nav.{k}">{e(T["common.nav." + k][0])}</a>' for h, k in navs)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!doctype html>
<html lang="{lang}" dir="{dir_}" class="i18n-loading">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title{ti}>{e(title)}</title>
<meta name="description" content="{e(meta)}"{mi(0)}>
{robots}<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"{' data-i18n-attr="content:' + title_key + '"' if title_key in T else ''}>
<meta property="og:description" content="{e(meta)}"{mi(0)}>
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Fatumon">
<meta property="og:image" content="https://fatumon.com/assets/brand/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Fatumon logo" data-i18n-attr="content:common.og.alt">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://fatumon.com/assets/brand/og-image.png">
<meta name="theme-color" content="#060912">
<link rel="icon" href="{r}assets/brand/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="{r}assets/brand/logo.svg">
<link rel="apple-touch-icon" href="{r}assets/brand/apple-touch-icon.png">
<link rel="stylesheet" href="{r}assets/style.css">
<script src="{r}assets/app.js" defer></script>
<noscript><style>html.i18n-loading body{{visibility:visible}}</style></noscript>
{extra_head}</head>
<body data-page="{nav or path or 'home'}"{' data-fixed-lang="1"' if not chrome_i18n else ''}>

<div class="bg" aria-hidden="true">
  <div class="blob blob-violet"></div>
  <div class="blob blob-blue"></div>
  <div class="blob blob-pink"></div>
  <canvas id="stars"></canvas>
</div>

<header class="site-head">
  <div class="wrap head-inner">
    <a class="logo" href="{r}./"><img src="{r}assets/brand/logo.svg" alt="" width="28" height="28"><span>Fatumon</span></a>
    <nav class="nav" id="nav" aria-label="Main navigation" data-i18n-attr="aria-label:common.nav.label">
      {nav_html}
    </nav>
    <div class="head-tools">
      <div class="lang" role="group" aria-label="Language" data-i18n-attr="aria-label:common.lang.label">
        <button type="button" data-lang="en" aria-pressed="true">EN</button>
        <span aria-hidden="true">|</span>
        <button type="button" data-lang="ru" aria-pressed="false">RU</button>
      </div>
      <button type="button" class="burger" aria-expanded="false" aria-controls="nav" aria-label="Menu" data-i18n-attr="aria-label:common.burger">
        <svg class="ic-open" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 5h14M3 10h14M3 15h14"/></svg>
        <svg class="ic-close" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 5l10 10M15 5L5 15"/></svg>
      </button>
    </div>
  </div>
</header>

<main>
{body}
</main>

<footer class="site-foot">
  <div class="wrap foot-inner">
    <div class="foot-links">
      <a href="{r}terms/" data-i18n="common.footer.terms">{e(T["common.footer.terms"][0])}</a>
      <a href="{r}privacy/" data-i18n="common.footer.privacy">{e(T["common.footer.privacy"][0])}</a>
      <a href="{r}delete-account/" data-i18n="common.footer.delete">{e(T["common.footer.delete"][0])}</a>
      <a href="{r}contact/" data-i18n="common.footer.contact">{e(T["common.footer.contact"][0])}</a>
      <a href="mailto:{MAIL}">{MAIL}</a>
    </div>
    <div class="copy" data-i18n="common.footer.copy">{e(T["common.footer.copy"][0])}</div>
  </div>
  <div class="wrap"><p class="foot-disclaimer" data-i18n="common.footer.disclaimer">{e(T["common.footer.disclaimer"][0])}</p></div>
</footer>

</body>
</html>
"""


def head_block(tag_key, h1_key, lead_key=None, mascot=True, narrow=False):
    lead = f"\n      {tx(lead_key, 'p', 'lead')}" if lead_key else ""
    m = f'\n    <div class="mascot mascot-sm">\n{MASCOT}\n    </div>' if mascot else ""
    return f"""  <section class="wrap page-head{' page-head-mascot' if mascot else ''}{' narrow' if narrow else ''}">
    <div>
      {tx(tag_key, 'span', 'tag')}
      {tx(h1_key, 'h1')}{lead}
    </div>{m}
  </section>"""


def icons(r, ids):
    return "\n".join(f'        <li><img src="{r}assets/games/icons/icon_{g}.webp" alt="{e(GAME_NAMES[g])}" width="256" height="256" loading="lazy"></li>' for g in ids)


# ---------------------------------------------------------------------------------------------------------------
# Страницы
# ---------------------------------------------------------------------------------------------------------------
def build_home():
    body = f"""  <section class="wrap hero">
    <div>
      {tx('home.hero.tag', 'span', 'tag')}
      {tx('home.hero.title', 'h1')}
      {tx('home.hero.lead', 'p', 'lead')}
      <div class="hero-actions">
        <a class="btn btn-primary" href="{PLAY_URL}" target="_blank" rel="noopener" data-i18n="common.play">{e(T['common.play'][0])}</a>
        <a class="btn btn-ghost" href="trader/" data-i18n="home.hero.trader">{e(T['home.hero.trader'][0])}</a>
      </div>
    </div>
    <div class="mascot">
{MASCOT}
    </div>
  </section>

  <section class="wrap section">
    <div class="grid-2 products">
      <div class="card card-lg product">
        <span class="status ok" data-i18n="common.now">{e(T['common.now'][0])}</span>
        {tx('home.game.title', 'h2')}
        {tx('home.game.text', 'p')}
        <ul class="home-games-icons">
{icons('', ['siege', 'runner3d', 'iqblocks', 'rhythm', 'match', 'jetpack'])}
        </ul>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{PLAY_URL}" target="_blank" rel="noopener" data-i18n="common.play">{e(T['common.play'][0])}</a>
          <a class="btn btn-ghost" href="games/" data-i18n="home.game.more">{e(T['home.game.more'][0])}</a>
        </div>
      </div>
      <div class="card card-lg product">
        <span class="status" data-i18n="common.soon">{e(T['common.soon'][0])}</span>
        {tx('home.trader.title', 'h2')}
        {tx('home.trader.text', 'p')}
        {TRADER_ART}
        <div class="hero-actions">
          <a class="btn btn-ghost" href="trader/" data-i18n="home.trader.more">{e(T['home.trader.more'][0])}</a>
        </div>
      </div>
    </div>
  </section>"""
    return page("", "home.title", "home.meta", body, nav="home")


def build_games():
    r = "../"
    cards = "\n".join(f"""      <div class="card game-card">
        <img src="{r}assets/games/icons/icon_{g}.webp" alt="" width="256" height="256" loading="lazy">
        <div><h3>{e(GAME_NAMES[g])}</h3>{tx('games.g.' + g, 'p')}</div>
      </div>""" for g in GAMES)
    feats = "\n".join(f"        <li>{tx('games.f.' + k)}</li>" for k in ("daily", "cards", "friends", "fair"))
    body = f"""{head_block('games.tag', 'games.h1', 'games.lead')}
  <section class="wrap section" style="padding-top:8px">
    <div class="hero-actions">
      <a class="btn btn-primary" href="{PLAY_URL}" target="_blank" rel="noopener" data-i18n="common.play">{e(T['common.play'][0])}</a>
      <a class="btn btn-ghost" href="{BOT_URL}" target="_blank" rel="noopener" data-i18n="games.bot">{e(T['games.bot'][0])}</a>
    </div>
  </section>
  <section class="wrap section">
    <div class="section-head">{tx('games.list.title', 'h2')}</div>
    <div class="game-grid">
{cards}
    </div>
  </section>
  <section class="wrap section">
    <div class="card card-lg block">
      {tx('games.f.title', 'h2')}
      <ul class="list">
{feats}
      </ul>
    </div>
  </section>"""
    return page("games", "games.title", "games.meta", body, nav="games", depth=1)


def build_trader():
    steps = "\n".join(f"""      <div class="card step">
        <span class="num">0{i}</span>
        {tx(f'trader.how.s{i}.title', 'h3')}
        {tx(f'trader.how.s{i}.text', 'p')}
      </div>""" for i in (1, 2, 3))
    nots = "\n".join(f"        <li>{tx('trader.not.' + str(i))}</li>" for i in (1, 2, 3))
    body = f"""{head_block('trader.tag', 'trader.h1', 'trader.lead')}
  <section class="wrap section narrow" style="padding-top:0">{TRADER_ART}</section>
  <section class="wrap section">
    <div class="section-head">{tx('trader.how.title', 'h2')}</div>
    <div class="steps">
{steps}
    </div>
  </section>
  <section class="wrap section">
    <div class="card card-lg block">
      {tx('trader.not.title', 'h2')}
      <ul class="list">
{nots}
      </ul>
      {tx('trader.status', 'p', 'note')}
    </div>
    {tx('trader.disclaimer', 'p', 'legal-note trader-note')}
  </section>"""
    return page("trader", "trader.title", "trader.meta", body, nav="trader", depth=1)


def build_about():
    lis = "\n".join(f"        <li>{tx('about.l' + str(i))}</li>" for i in (1, 2, 3))
    body = f"""{head_block('about.tag', 'about.h1', 'about.lead', narrow=True)}
  <section class="wrap section narrow stack">
    <div class="card card-lg block">
      {tx('about.p1.title', 'h2')}
      {tx('about.p1.text', 'p')}
    </div>
    <div class="card card-lg block">
      {tx('about.p2.title', 'h2')}
      <ul class="list">
{lis}
      </ul>
    </div>
    <div class="card card-lg block">
      {tx('about.p3.title', 'h2')}
      {tx('about.p3.text', 'p')}
    </div>
  </section>"""
    return page("about", "about.title", "about.meta", body, nav="about", depth=1)


def build_contact():
    body = f"""{head_block('contact.tag', 'contact.h1')}
  <section class="wrap section" style="padding-top:8px">
    <div class="grid-2">
      <a class="card contact-card" href="mailto:{MAIL}">
        {tx('contact.mail.label', 'span', 'label')}
        <strong>{MAIL}</strong>
        {tx('contact.mail.text', 'p')}
      </a>
      <a class="card contact-card" href="{BOT_URL}" target="_blank" rel="noopener">
        {tx('contact.bot.label', 'span', 'label')}
        <strong>@fatumon_bot</strong>
        {tx('contact.bot.text', 'p')}
      </a>
    </div>
    <p style="margin-top:18px"><a href="../delete-account/" data-i18n="contact.delete">{e(T['contact.delete'][0])}</a></p>
  </section>"""
    return page("contact", "contact.title", "contact.meta", body, nav="contact", depth=1)


def build_delete():
    how = "\n".join(f"        <li>{tx('delete.how.' + str(i))}</li>" for i in (1, 2, 3))
    what = "\n".join(f"        <li>{tx('delete.what.' + str(i))}</li>" for i in (1, 2, 3, 4))
    body = f"""{head_block('delete.tag', 'delete.h1', 'delete.lead', mascot=False, narrow=True)}
  <section class="wrap section narrow stack" style="padding-top:8px">
    <div class="card card-lg block">
      {tx('delete.how.title', 'h2')}
      <ul class="list">
{how}
      </ul>
      <p style="margin-top:14px"><a class="btn btn-primary" href="mailto:{MAIL}?subject=Delete%20my%20account">{MAIL}</a></p>
    </div>
    <div class="card card-lg block">
      {tx('delete.what.title', 'h2')}
      <ul class="list">
{what}
      </ul>
    </div>
    <div class="card card-lg block">
      {tx('delete.when.title', 'h2')}
      {tx('delete.when.text', 'p')}
    </div>
  </section>"""
    return page("delete-account", "delete.title", "delete.meta", body, nav="delete", depth=1)


def build_404():
    body = f"""  <section class="wrap page-head" style="min-height:50vh">
    <span class="tag">// 404</span>
    {tx('notfound.h1', 'h1')}
    {tx('notfound.text', 'p', 'lead')}
    <div class="hero-actions" style="margin-top:20px"><a class="btn btn-primary" href="/" data-i18n="notfound.home">{e(T['notfound.home'][0])}</a></div>
  </section>"""
    s = page("", "notfound.title", "notfound.text", body, nav="404", noindex=True)
    return s.replace('href="./"', 'href="/"').replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/') \
            .replace('href="games/', 'href="/games/').replace('href="trader/', 'href="/trader/').replace('href="about/', 'href="/about/') \
            .replace('href="contact/', 'href="/contact/').replace('href="terms/', 'href="/terms/').replace('href="privacy/', 'href="/privacy/') \
            .replace('href="delete-account/', 'href="/delete-account/')


# ---------------------------------------------------------------------------------------------------------------
# Условия и Политика: Markdown → HTML, по странице на язык
# ---------------------------------------------------------------------------------------------------------------
LINKS = [(MAIL, f'<a href="mailto:{MAIL}">{MAIL}</a>'),
         ("fatumon.com/delete-account", '<a href="https://fatumon.com/delete-account/">fatumon.com/delete-account</a>'),
         ("play.fatumon.com", f'<a href="{PLAY_URL}">play.fatumon.com</a>')]


def inline(s):
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    for a, b in LINKS:
        s = s.replace(e(a), b, 1) if a != "play.fatumon.com" else s
    s = re.sub(r"(?<![/\w])play\.fatumon\.com(?![/\w])", f'<a href="{PLAY_URL}">play.fatumon.com</a>', s)
    return s


def md_to_html(md):
    out, lst, para = [], [], []
    title = ""

    def flush():
        nonlocal lst, para
        if para:
            out.append("<p>" + " ".join(inline(x) for x in para) + "</p>")
            para = []
        if lst:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + "</ul>")
            lst = []
    lines = md.splitlines()
    for ln in lines:
        s = ln.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            continue
        if not s:
            flush()
            continue
        if s.startswith("## "):
            flush()
            out.append(f"<h2>{inline(s[3:])}</h2>")
        elif s.startswith("- "):
            if para:
                flush()
            lst.append(s[2:])
        else:
            if lst:
                flush()
            para.append(s)
    flush()
    return title, out


def fmt_date(d, lang):
    if lang in MONTHS:
        return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"
    return d.isoformat()


def build_legal(doc, lang, effective):
    src = LEGAL_SRC / f"{doc}.{lang}.md"
    if not src.exists():
        return None
    md = src.read_text(encoding="utf-8").replace("{effective}", fmt_date(effective, lang))
    title, parts = md_to_html(md)
    meta_line, rest = parts[0], parts[1:]          # первая строка — «Version 1.0 · Effective …»
    depth = 1 if lang == "en" else 2
    r = "../" * depth
    others = " · ".join(
        (f'<b>{e(name)}</b>' if code == lang else f'<a href="{r}{doc}/{"" if code == "en" else code + "/"}" hreflang="{code}" lang="{code}">{e(name)}</a>')
        for code, name in LEGAL_LANGS if (LEGAL_SRC / f"{doc}.{code}.md").exists())
    dir_ = "rtl" if lang in RTL else "ltr"
    body = f"""  <section class="wrap page-head narrow" lang="{lang}" dir="{dir_}">
    <span class="tag" lang="en" dir="ltr">// {'TERMS' if doc == 'terms' else 'PRIVACY'}</span>
    <h1>{e(title)}</h1>
    {meta_line.replace('<p>', '<p class="lead">')}
    <p class="legal-langs"><span data-i18n="legal.langs" data-ui-lang lang="en" dir="ltr">{e(T['legal.langs'][0])}</span> {others}</p>
  </section>
  <section class="wrap section narrow" style="padding-top:8px">
    <article class="card card-lg legal-card" lang="{lang}" dir="{dir_}">
      {chr(10).join('      ' + p for p in rest).strip()}
    </article>
  </section>"""
    # /terms/?lang=xx (старые ссылки из игры) → /terms/xx/
    redirect = ""
    if lang == "en":
        codes = [c for c, _ in LEGAL_LANGS if c != "en" and (LEGAL_SRC / f"{doc}.{c}.md").exists()]
        redirect = ("<script>(function(){var q=new URLSearchParams(location.search).get('lang');"
                    f"var ok={json.dumps(codes)};if(q&&ok.indexOf(q)>=0)location.replace(q+'/'+location.hash);}})();</script>\n")
    path = f"{doc}" if lang == "en" else f"{doc}/{lang}"
    meta = title
    s = page(path, f"{title} — Fatumon", meta, body, nav=doc, depth=depth, extra_head=redirect)
    if lang != "en":
        s = s.replace('<link rel="canonical"', f'<link rel="alternate" hreflang="en" href="https://fatumon.com/{doc}/">\n<link rel="canonical"', 1)
    return s


def write(rel, text):
    p = SITE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    return rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--effective", default=dt.date.today().isoformat(), help="дата вступления Условий и Политики (ГГГГ-ММ-ДД)")
    ap.add_argument("--force-outdated", action="store_true", help="run although the texts here are older than docs/")
    a = ap.parse_args()
    if not a.force_outdated:
        # 21.12.2026: docs/ was edited by hand after this generator (delete-account, 13+ terms). A full run would undo that.
        ap.error("texts in this script are older than docs/; edit docs/ and i18n/*.json directly")
    eff = dt.date.fromisoformat(a.effective)
    done = [write("index.html", build_home()), write("games/index.html", build_games()), write("trader/index.html", build_trader()),
            write("about/index.html", build_about()), write("contact/index.html", build_contact()),
            write("delete-account/index.html", build_delete()), write("404.html", build_404())]
    for doc in ("terms", "privacy"):
        for code, _ in LEGAL_LANGS:
            s = build_legal(doc, code, eff)
            if s:
                done.append(write(f"{doc}/index.html" if code == "en" else f"{doc}/{code}/index.html", s))
    write("i18n/en.json", json.dumps({k: v[0] for k, v in T.items()}, ensure_ascii=False, indent=2) + "\n")
    write("i18n/ru.json", json.dumps({k: v[1] for k, v in T.items()}, ensure_ascii=False, indent=2) + "\n")
    print(f"pages: {len(done)}, keys: {len(T)}, effective: {eff.isoformat()}")


if __name__ == "__main__":
    main()
