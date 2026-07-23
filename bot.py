# ============================================================
#  ASTRA WAIFU BOT — bot.py
#  Stage 2 — No events, clean build
# ============================================================

import telebot
import random
from datetime import datetime, timezone
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

import config
import database as db
import admin as adm
import roles as r
import uploader as upl
import codes as cd
import collection as col
import shop as sh
import horror as hr
import spy as sp
import vampire as vp
import events_advanced as ea
import dark_universe as du
import horror_events as he
import extra_systems as ex
import spawn as spw
import waifu_shop as ws
import inline_collection as ic

bot = telebot.TeleBot(config.BOT_TOKEN, parse_mode="HTML")

# ── Inject bot into modules ──────────────────────────────────
adm.bot = bot
upl.bot = bot
cd.bot  = bot
col.bot = bot
sh.bot  = bot
hr.bot  = bot
sp.bot  = bot
vp.bot  = bot
ea.bot  = bot
du.bot  = bot
he.bot  = bot
ex.bot  = bot
spw.bot = bot
ws.bot  = bot
ic.bot  = bot

# ── Web App URL ───────────────────────────────────────────────
WEBAPP_URL = config.WEBAPP_URL  # set in config.py / .env

# ============================================================
#  GATE DECORATOR
# ============================================================
def gate(func):
    def wrapper(msg):
        uid = msg.from_user.id
        if not adm.check_access(uid):
            bot.reply_to(msg, adm.access_denied_text(uid)); return
        if uid != config.OWNER_ID and not adm.check_forced_join(uid):
            bot.reply_to(msg,
                f"{config.BOT_TAG}\n\n<b>🔒 Join Required</b>\n\n"
                f"Join our communities first to use the bot.",
                reply_markup=adm.forced_join_keyboard()
            ); return
        return func(msg)
    wrapper.__name__ = func.__name__
    return wrapper

# ============================================================
#  WALLET TEXT
# ============================================================
def wallet_text(player: dict) -> str:
    t = player["tickets"]
    return (
        f"{config.BOT_TAG}\n\n"
        f"<b>◈ {player['first_name']}'s Wallet</b>\n"
        f"{config.DIVIDER}\n\n"
        f"<b>💰 Currencies</b>\n"
        f"🪙 Coins          ◇ <b>{db.format_number(player['coins'])}</b>\n"
        f"🌀 Myst           ◇ <b>{db.format_number(player['myst'])}</b>\n"
        f"🩸 Blood Shards   ◇ <b>{db.format_number(player['blood_shards'])}</b>\n"
        f"💀 Soul Dust      ◇ <b>{db.format_number(player['soul_dust'])}</b>\n"
        f"🔐 Encrypted Keys ◇ <b>{db.format_number(player['encrypted_keys'])}</b>\n\n"
        f"<b>🎟️ Tickets</b>\n"
        f"☀️ Summer         ◇ <b>{t.get('summer',0)}</b>\n"
        f"❄️ Winter         ◇ <b>{t.get('winter',0)}</b>\n"
        f"🌌 Celestial      ◇ <b>{t.get('celestial',0)}</b>\n"
        f"🍂 Holiday        ◇ <b>{t.get('holiday',0)}</b>\n"
        f"🩸 Blood Moon     ◇ <b>{t.get('blood_moon',0)}</b>\n"
        f"💀 Void Pass      ◇ <b>{t.get('void_pass',0)}</b>\n\n"
        f"<b>🎰 Spin</b>\n"
        f"Tokens  ◇ <b>{player['spin_tokens']}</b>\n"
        f"Pity    ◇ <b>{player['pity_counter']}/30</b>\n"
        f"Streak  ◇ <b>{player['streak']} days</b>"
        + (f"\n\n🧛 <b>Vampire</b>" if player.get("is_vampire") else "")
        + (f"\n🔐 <b>{player['spy_rank']}</b>" if player.get("spy_rank") else "")
        + (f"\n{r.role_badge(r.get_role(player['user_id']))}" if r.get_role(player["user_id"]) != config.ROLE_USER else "")
    )

# ============================================================
#  SEND REAL START
# ============================================================
def send_real_start(chat_id: int, user):
    player = db.get_or_create_player(
        user.id, user.username or "", user.first_name or "Wanderer"
    )
    first = player.get("total_cards", 0) == 0 and player.get("coins", 0) == 0
    if first:
        db.add_coins(user.id, 200)
        db.add_myst(user.id, 50)
        db.increment_player(user.id, "spin_tokens", 3)

    kb = InlineKeyboardMarkup(row_width=2)
    if WEBAPP_URL:
        kb.add(InlineKeyboardButton("🌐 Open Astra (Play Now)", web_app=WebAppInfo(url=WEBAPP_URL)))
    kb.add(
        InlineKeyboardButton("🌸 Support", url="https://t.me/AstraCollectorsNetwork"),
        InlineKeyboardButton("🎗️ Update",  url="https://t.me/ZenithForge01"),
        InlineKeyboardButton("💫 Owner",   url="https://t.me/yuishoshi"),
        InlineKeyboardButton("🌍 Add Me",  url="https://t.me/AstraDracoQuest_bot?startgroup=true"),
    )
    kb.add(InlineKeyboardButton("🕵🏻‍♀️ Guide", callback_data="start_guide"))

    text = (
        "💌 ʜᴇʟʟᴏ, ᴅᴇᴀʀ ᴄᴏʟʟᴇᴄᴛᴏʀ~! 💖\n\n"
        "ɪ'ᴍ ᴀꜱᴛʀᴀ, ᴛʜᴇ ɢᴜᴀʀᴅɪᴀɴ ᴏꜰ ᴛʜᴇ ᴡᴀɪꜰᴜ ꜱᴛᴀʀ 🪭\n\n"
        "🌑 ᴀ ᴅᴀʀᴋ ᴜɴɪᴠᴇʀꜱᴇ ᴏꜰ ᴡᴀɪꜰᴜꜱ, ʜᴏʀʀᴏʀ, ᴠᴀᴍᴘɪʀᴇꜱ ᴀɴᴅ ꜱᴇᴄʀᴇᴛꜱ.\n"
        "💓 ᴛʜᴇ ꜱᴇʀᴠᴇʀ ʜᴇᴀʀᴛʙᴇᴀᴛ ʜᴀꜱ ᴅᴇᴛᴇᴄᴛᴇᴅ ʏᴏᴜ.\n"
        "ꜱᴏᴍᴇᴛʜɪɴɢ ꜱᴛɪʀꜱ ɪɴ ᴛʜᴇ ᴠᴏɪᴅ...  ✨\n\n"
        "🌸 ᴄᴏʟʟᴇᴄᴛ ᴄᴜᴛᴇ ᴀɴᴅ ᴘᴏᴡᴇʀꜰᴜʟ ᴡᴀɪꜰᴜꜱ.\n"
        "💎 ꜰɪɴᴅ ʀᴀʀᴇ ᴀɴᴅ ᴍʏᴛʜɪᴄ ᴄʜᴀʀᴀᴄᴛᴇʀꜱ.\n"
        "🎁 ɢʀᴏᴡ ʏᴏᴜʀ ᴅʀᴇᴀᴍ ᴄᴏʟʟᴇᴄᴛɪᴏɴ.\n"
        "✨ ᴀɴᴅ ʙᴇᴄᴏᴍᴇ ᴀ ʟᴇɢᴇɴᴅ!\n\n"
        "🌠 ᴀ ᴍʏꜱᴛᴇʀɪᴏᴜꜱ ᴡᴀɪꜰᴜ ɪꜱ ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ʏᴏᴜ...\n"
        "ᴡɪʟʟ ʏᴏᴜ ᴄʟᴀɪᴍ ʜᴇʀ? 💕"
        + (f"\n\n<b>Welcome gift:</b> 🪙200 Coins · 🌀50 Myst · 🎰3 Tokens" if first else "")
    )
    adm.send_start_message(chat_id, text, kb)

@bot.callback_query_handler(func=lambda c: c.data == "start_guide")
def cb_start_guide(call):
    kb = InlineKeyboardMarkup(row_width=2)
    if WEBAPP_URL:
        kb.add(InlineKeyboardButton("🌐 Open Astra (Play Now)", web_app=WebAppInfo(url=WEBAPP_URL)))
    kb.add(
        InlineKeyboardButton("🌸 Support", url="https://t.me/AstraCollectorsNetwork"),
        InlineKeyboardButton("🎗️ Update",  url="https://t.me/ZenithForge01"),
        InlineKeyboardButton("💫 Owner",   url="https://t.me/yuishoshi"),
        InlineKeyboardButton("🌍 Add Me",  url="https://t.me/AstraDracoQuest_bot?startgroup=true"),
    )
    kb.add(InlineKeyboardButton("◀ Back", callback_data="start_back"))
    bot.send_message(call.message.chat.id,
        f"{config.BOT_TAG}\n\n"
        f"<b>🕵🏻‍♀️ Quick Guide</b>\n{config.DIVIDER}\n\n"
        f"/wallet — Check your balance\n"
        f"/spin — Pull for waifus\n"
        f"/collection — View your gallery\n"
        f"/shop — Buy tickets & tokens\n"
        f"/help — Full command list\n\n"
        f"<i>Tap below to join our community or play in the web app.</i>",
        reply_markup=kb
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "start_back")
def cb_start_back(call):
    bot.answer_callback_query(call.id)
    send_real_start(call.message.chat.id, call.from_user)

# ============================================================
#  /start
# ============================================================
@bot.message_handler(commands=["start"])
def cmd_start(msg):
    uid = msg.from_user.id
    if not adm.check_access(uid):
        bot.reply_to(msg, adm.access_denied_text(uid)); return
    if uid != config.OWNER_ID and not adm.check_forced_join(uid):
        bot.send_message(msg.chat.id,
            f"{config.BOT_TAG}\n\n<b>🔒 Join Required</b>\n\n"
            f"Join our communities to use <b>Astra Waifu Bot</b>.\n\n"
            f"1️⃣ Join the Support Group\n"
            f"2️⃣ Join the Update Channel\n\n"
            f"Then tap ✅ Verify below.",
            reply_markup=adm.forced_join_keyboard()
        ); return
    send_real_start(msg.chat.id, msg.from_user)

@bot.message_handler(commands=["play"])
@gate
def cmd_play(msg):
    if not WEBAPP_URL:
        bot.reply_to(msg, "🌐 Web app not configured yet."); return
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🌐 Open Astra", web_app=WebAppInfo(url=WEBAPP_URL)))
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n🌐 <b>Tap below to play in the full web experience.</b>",
        reply_markup=kb
    )

# ============================================================
#  /wallet /bal
# ============================================================
@bot.message_handler(commands=["wallet", "bal"])
@gate
def cmd_wallet(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].startswith("@"):
        t = db.get_player_by_username(args[1])
        if not t: bot.reply_to(msg, "❌ Player not found."); return
        if not t.get("profile_public", True): bot.reply_to(msg, "🔒 Private wallet."); return
        bot.reply_to(msg, wallet_text(t)); return
    p  = db.get_or_create_player(msg.from_user.id, msg.from_user.username or "", msg.from_user.first_name or "Wanderer")
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🔄 Refresh",  callback_data="wallet"),
        InlineKeyboardButton("💱 Exchange", callback_data="exchange"),
    )
    bot.reply_to(msg, wallet_text(p), reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "wallet")
def cb_wallet(call):
    p = db.get_player(call.from_user.id) or db.get_or_create_player(
        call.from_user.id, call.from_user.username or "", call.from_user.first_name or "Wanderer")
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("🔄 Refresh", callback_data="wallet"),
           InlineKeyboardButton("💱 Exchange", callback_data="exchange"))
    try:
        bot.edit_message_text(wallet_text(p), call.message.chat.id,
                              call.message.message_id, reply_markup=kb)
    except Exception: pass
    bot.answer_callback_query(call.id, "✅ Refreshed")

# ============================================================
#  /daily
# ============================================================
@bot.message_handler(commands=["daily"])
@gate
def cmd_daily(msg):
    uid    = msg.from_user.id
    player = db.get_or_create_player(uid, msg.from_user.username or "", msg.from_user.first_name or "Wanderer")
    now    = db.now_utc()
    last   = player.get("last_daily")
    if last:
        if last.tzinfo is None: last = last.replace(tzinfo=timezone.utc)
        hrs = (now - last).total_seconds() / 3600
        if hrs < config.DAILY_COOLDOWN_HOURS:
            rem  = config.DAILY_COOLDOWN_HOURS - hrs
            h, m = int(rem), int((rem % 1) * 60)
            bot.reply_to(msg, f"⏳ Already claimed!\n\nNext claim in: <b>{h}h {m}m</b>"); return

    streak = player.get("streak", 0)
    if last:
        gap    = (now - last).total_seconds() / 3600
        streak = streak + 1 if gap <= 48 else 1
    else:
        streak = 1
    longest = max(streak, player.get("longest_streak", 0))

    coins = random.randint(config.DAILY_COINS_MIN, config.DAILY_COINS_MAX)
    myst  = 0
    spins = config.DAILY_SPIN_TOKENS
    bonus = ""

    if streak in config.STREAK_BONUSES:
        bc, bm, bs = config.STREAK_BONUSES[streak]
        coins += bc; myst += bm; spins += bs
        bonus  = f"\n\n🎉 <b>Day {streak} Streak Bonus!</b>\n🪙 +{bc}"
        if bm: bonus += f" · 🌀 +{bm}"
        if bs: bonus += f" · 🎰 +{bs} Token"

    db.add_coins(uid, coins)
    if myst:  db.add_myst(uid, myst)
    db.increment_player(uid, "spin_tokens", spins)
    db.update_player(uid, {"last_daily": now, "streak": streak, "longest_streak": longest})

    sbar = "🔥" * min(streak, 10) + (f" ×{streak}" if streak > 10 else "")
    kb   = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("🎰 Spin", callback_data="spin_menu"),
           InlineKeyboardButton("💰 Wallet", callback_data="wallet"))
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n<b>✦ Daily Reward!</b>\n{config.DIVIDER}\n\n"
        f"🪙 <b>+{db.format_number(coins)} Coins</b>\n"
        + (f"🌀 <b>+{myst} Myst</b>\n" if myst else "")
        + f"🎰 <b>+{spins} Token</b>\n\n"
        f"Streak: {sbar} Day {streak}" + bonus,
        reply_markup=kb
    )

# ============================================================
#  /streak
# ============================================================
@bot.message_handler(commands=["streak"])
@gate
def cmd_streak(msg):
    p  = db.get_or_create_player(msg.from_user.id, msg.from_user.username or "", msg.from_user.first_name or "Wanderer")
    s  = p.get("streak", 0)
    lo = p.get("longest_streak", 0)
    ms = sorted(config.STREAK_BONUSES.keys())
    nx = next((m for m in ms if m > s), None)
    bar = "█" * min(s, 30) + "░" * max(0, 30 - s)
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n<b>🔥 Streak</b>\n{config.DIVIDER}\n\n"
        f"Current  ◇ <b>{s} days</b>\n"
        f"Best     ◇ <b>{lo} days</b>\n\n"
        f"<code>{bar}</code>  {s}/30\n\n"
        f"<b>Milestones:</b>\n"
        f"Day 3  → 🪙 +50\n"
        f"Day 7  → 🪙 +100 · 🌀 +50 · 🎰 +1\n"
        f"Day 14 → 🪙 +200 · 🌀 +100 · 🎰 +1\n"
        f"Day 30 → 🪙 +500 · 🌀 +300 · 🎰 +2\n\n"
        + (f"<i>Next bonus at Day {nx}</i>" if nx else "<i>🏆 All milestones reached!</i>")
    )

# ============================================================
#  /transfer
# ============================================================
@bot.message_handler(commands=["transfer"])
@gate
def cmd_transfer(msg):
    args = msg.text.split()
    if len(args) < 4:
        bot.reply_to(msg, "❌ Usage: <code>/transfer 🪙 500 @username</code>"); return
    c_raw, amt_raw, t_raw = args[1], args[2], args[3]
    try:
        amount = int(amt_raw)
        if amount < config.TRANSFER_MIN: raise ValueError
    except ValueError:
        bot.reply_to(msg, f"❌ Minimum transfer: {config.TRANSFER_MIN}"); return
    if "🪙" in c_raw or "coin" in c_raw.lower(): currency, icon = "coins", "🪙"
    elif "🌀" in c_raw or "myst" in c_raw.lower(): currency, icon = "myst", "🌀"
    else:
        bot.reply_to(msg, "❌ Only 🪙 Coins and 🌀 Myst can be transferred."); return
    target = db.get_player_by_username(t_raw)
    if not target: bot.reply_to(msg, "❌ Player not found."); return
    if target["user_id"] == msg.from_user.id: bot.reply_to(msg, "❌ Can't transfer to yourself."); return
    sender = db.get_player(msg.from_user.id)
    if sender[currency] < amount:
        bot.reply_to(msg, f"❌ Not enough {icon}. You have <b>{db.format_number(sender[currency])}</b>."); return
    db.increment_player(msg.from_user.id, currency, -amount)
    db.increment_player(target["user_id"], currency, amount)
    tlink = r.clickable(target["user_id"], target["first_name"])
    bot.reply_to(msg, f"✅ Sent <b>{icon} {db.format_number(amount)}</b> to {tlink}!")
    try:
        slink = r.clickable(msg.from_user.id, msg.from_user.first_name)
        bot.send_message(target["user_id"],
            f"{config.BOT_TAG}\n\n💸 <b>You received {icon} {db.format_number(amount)}</b> from {slink}!")
    except Exception: pass

# ============================================================
#  /exchange
# ============================================================
@bot.message_handler(commands=["exchange"])
@gate
def cmd_exchange(msg):
    p  = db.get_or_create_player(msg.from_user.id, msg.from_user.username or "", msg.from_user.first_name or "Wanderer")
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(f"🪙 → 🌀  ({config.COIN_TO_MYST_RATE} coins = 1 myst)", callback_data="ex_c2m"),
        InlineKeyboardButton(f"🌀 → 🪙  (1 myst = {config.MYST_TO_COIN_RATE} coins)",  callback_data="ex_m2c"),
    )
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n<b>💱 Exchange</b>\n{config.DIVIDER}\n\n"
        f"🪙 Coins: <b>{db.format_number(p['coins'])}</b>\n"
        f"🌀 Myst:  <b>{db.format_number(p['myst'])}</b>",
        reply_markup=kb
    )

@bot.callback_query_handler(func=lambda c: c.data in ["ex_c2m","ex_m2c"])
def cb_exchange(call):
    p = db.get_player(call.from_user.id)
    if not p: bot.answer_callback_query(call.id, "Use /start first."); return
    if call.data == "ex_c2m":
        rate   = config.COIN_TO_MYST_RATE
        max_ex = p["coins"] // rate
        if max_ex < 1: bot.answer_callback_query(call.id, f"❌ Need {rate} 🪙 coins."); return
        db.increment_player(call.from_user.id, "coins", -(max_ex * rate))
        db.add_myst(call.from_user.id, max_ex)
        bot.answer_callback_query(call.id, f"✅ Got {max_ex} 🌀")
        bot.edit_message_text(
            f"✅ Exchanged 🪙 {db.format_number(max_ex * rate)} → 🌀 {max_ex}",
            call.message.chat.id, call.message.message_id)
    else:
        have = p["myst"]
        if have < 1: bot.answer_callback_query(call.id, "❌ No 🌀 Myst."); return
        coins_got = have * config.MYST_TO_COIN_RATE
        db.increment_player(call.from_user.id, "myst", -have)
        db.add_coins(call.from_user.id, coins_got)
        bot.answer_callback_query(call.id, f"✅ Got {db.format_number(coins_got)} 🪙")
        bot.edit_message_text(
            f"✅ Exchanged 🌀 {have} → 🪙 {db.format_number(coins_got)}",
            call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data == "exchange")
def cb_exchange_menu(call):
    p = db.get_player(call.from_user.id)
    if not p:
        bot.answer_callback_query(call.id, "Use /start first."); return
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(f"🪙 → 🌀  ({config.COIN_TO_MYST_RATE} coins = 1 myst)", callback_data="ex_c2m"),
        InlineKeyboardButton(f"🌀 → 🪙  (1 myst = {config.MYST_TO_COIN_RATE} coins)",  callback_data="ex_m2c"),
    )
    try:
        bot.edit_message_text(
            f"{config.BOT_TAG}\n\n<b>💱 Exchange</b>\n{config.DIVIDER}\n\n"
            f"🪙 Coins: <b>{db.format_number(p['coins'])}</b>\n"
            f"🌀 Myst:  <b>{db.format_number(p['myst'])}</b>\n\n"
            f"<i>Select direction:</i>",
            call.message.chat.id, call.message.message_id,
            reply_markup=kb, parse_mode="HTML"
        )
    except Exception:
        bot.send_message(
            call.message.chat.id,
            f"{config.BOT_TAG}\n\n<b>💱 Exchange</b>\n{config.DIVIDER}\n\n"
            f"🪙 Coins: <b>{db.format_number(p['coins'])}</b>\n"
            f"🌀 Myst:  <b>{db.format_number(p['myst'])}</b>\n\n"
            f"<i>Select direction:</i>",
            reply_markup=kb, parse_mode="HTML"
        )
    bot.answer_callback_query(call.id)

# ============================================================
#  /profile
# ============================================================
@bot.message_handler(commands=["profile"])
@gate
def cmd_profile(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].startswith("@"):
        player = db.get_player_by_username(args[1])
        if not player: bot.reply_to(msg, "❌ Player not found."); return
    else:
        player = db.get_or_create_player(msg.from_user.id, msg.from_user.username or "", msg.from_user.first_name or "Wanderer")

    status = []
    if player.get("is_vampire"):   status.append("🧛 Vampire")
    if player.get("spy_rank"):     status.append(f"🔐 {player['spy_rank']}")
    if player.get("is_infected"):  status.append("🧬 Infected")
    if player.get("is_cursed"):    status.append("🧿 Cursed")
    role = r.get_role(player["user_id"])

    link = r.clickable(player["user_id"], player["first_name"])
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n"
        f"<b>👤 {link}</b>"
        + (f" (@{player['username']})" if player.get("username") else "") + "\n"
        f"{config.DIVIDER}\n\n"
        f"🃏 Cards    ◇ <b>{player.get('total_cards',0)}</b>\n"
        f"⭐ Score    ◇ <b>{db.format_number(player.get('collection_score',0))}</b>\n"
        f"🔥 Streak   ◇ <b>{player.get('streak',0)} days</b>\n"
        f"🏆 Best     ◇ <b>{player.get('longest_streak',0)} days</b>\n"
        f"Role        ◇ <b>{r.role_badge(role)}</b>\n"
        + (f"\nStatus: {' · '.join(status)}\n" if status else "")
        + (f"\nTitles: {', '.join(player.get('titles',[]))}\n" if player.get("titles") else "")
        + f"\n<i>Since {player['joined_at'].strftime('%d %b %Y')}</i>"
    )

# ============================================================
#  /leaderboard
# ============================================================
@bot.message_handler(commands=["leaderboard"])
@gate
def cmd_leaderboard(msg):
    top    = db.get_top_collectors()
    medals = ["🥇","🥈","🥉"]
    lines  = [f"{config.BOT_TAG}\n\n<b>📊 Top Collectors</b>\n{config.DIVIDER}\n"]
    for i, p in enumerate(top):
        m    = medals[i] if i < 3 else f"{i+1}."
        link = r.clickable(p["user_id"], p["first_name"])
        lines.append(f"{m} {link} — 🃏 {db.format_number(p.get('collection_score',0))}")
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(
        InlineKeyboardButton("🃏 Collection", callback_data="lb_collection"),
        InlineKeyboardButton("🪙 Coins",      callback_data="lb_coins"),
        InlineKeyboardButton("🌀 Myst",       callback_data="lb_myst"),
    )
    bot.reply_to(msg, "\n".join(lines), reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("lb_"))
def cb_lb(call):
    mode = call.data.replace("lb_","")
    cfgs = {
        "coins":      (db.get_top_coins,      "coins",            "🪙 Coins"),
        "myst":       (db.get_top_myst,       "myst",             "🌀 Myst"),
        "collection": (db.get_top_collectors, "collection_score", "🃏 Collection"),
    }
    fn, field, label = cfgs.get(mode, cfgs["collection"])
    top    = fn()
    medals = ["🥇","🥈","🥉"]
    lines  = [f"{config.BOT_TAG}\n\n<b>📊 {label}</b>\n{config.DIVIDER}\n"]
    for i, p in enumerate(top):
        m    = medals[i] if i < 3 else f"{i+1}."
        link = r.clickable(p["user_id"], p["first_name"])
        lines.append(f"{m} {link} — {label} {db.format_number(p.get(field,0))}")
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(
        InlineKeyboardButton("🃏 Collection", callback_data="lb_collection"),
        InlineKeyboardButton("🪙 Coins",      callback_data="lb_coins"),
        InlineKeyboardButton("🌀 Myst",       callback_data="lb_myst"),
    )
    try:
        bot.edit_message_text("\n".join(lines), call.message.chat.id,
                              call.message.message_id, reply_markup=kb)
    except Exception: pass
    bot.answer_callback_query(call.id)

# ============================================================
#  /redeem
# ============================================================
@bot.message_handler(commands=["redeem"])
@gate
def cmd_redeem(msg):
    cd.handle_redeem(msg)

# ============================================================
#  COLLECTION COMMANDS
# ============================================================
@bot.message_handler(commands=["collection"])
@gate
def cmd_collection(msg):
    col.handle_collection(msg)

@bot.message_handler(commands=["fragments"])
@gate
def cmd_fragments(msg):
    col.handle_fragments(msg)

@bot.message_handler(commands=["altar"])
@gate
def cmd_altar(msg):
    col.handle_altar_menu(msg.chat.id, msg.from_user.id)

@bot.message_handler(commands=["dna"])
@gate
def cmd_dna(msg):
    if "fuse" in msg.text.lower():
        col.handle_dna_fuse(msg)
    else:
        col.handle_dna_menu(msg.chat.id, msg.from_user.id)

@bot.message_handler(commands=["trade"])
@gate
def cmd_trade(msg):
    col.handle_trade_request(msg)

# ============================================================
#  SHOP / GIFT / CURSE COMMANDS
# ============================================================
@bot.message_handler(commands=["shop"])
@gate
def cmd_shop(msg):
    sh.handle_shop(msg)

@bot.message_handler(commands=["gift"])
@gate
def cmd_gift(msg):
    sh.handle_gift(msg)

@bot.message_handler(commands=["curse"])
@gate
def cmd_curse(msg):
    sh.handle_curse_cmd(msg)

@bot.message_handler(commands=["exorcise"])
@gate
def cmd_exorcise(msg):
    sh.handle_exorcise(msg)

# ============================================================
#  HORROR ESCAPE COMMANDS
# ============================================================
@bot.message_handler(commands=["escape"])
@gate
def cmd_escape(msg):
    args = msg.text.split()
    sub  = args[1].lower() if len(args) > 1 else "status"
    if sub == "join":
        hr.handle_escape_join(msg)
    elif sub == "leave":
        hr.handle_escape_leave(msg)
    elif sub == "end":
        hr.handle_escape_end(msg)
    elif sub == "status":
        hr.handle_escape_status(msg)
    elif sub == "revealagent":
        hr.handle_reveal_agent(msg)
    else:
        bot.reply_to(msg,
            "Usage:\n"
            "/escape join — Join lobby\n"
            "/escape leave — Leave lobby\n"
            "/escape status — Room + corruption\n"
            "/escape revealagent — Reveal agent\n"
            "/escape end — Force end (sudo only)"
        )

@bot.message_handler(commands=["corruption"])
@gate
def cmd_corruption(msg):
    hr.handle_corruption(msg)

# ============================================================
#  SPY / SHADOW AGENCY COMMANDS
# ============================================================
@bot.message_handler(commands=["agency"])
@gate
def cmd_agency(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "join":
        sp.handle_agency_join(msg)
    else:
        sp.handle_agency(msg)

@bot.message_handler(commands=["mission"])
@gate
def cmd_mission(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "complete":
        sp.handle_mission_complete(msg)
    else:
        sp.handle_mission_view(msg)

@bot.message_handler(commands=["deadrop"])
@gate
def cmd_deadrop(msg):
    sp.handle_deaddrop_submit(msg)

@bot.message_handler(commands=["mark"])
@gate
def cmd_mark(msg):
    sp.handle_mark(msg)

@bot.message_handler(commands=["dossier"])
@gate
def cmd_dossier(msg):
    sp.handle_dossier(msg)

@bot.message_handler(commands=["classified"])
@gate
def cmd_classified(msg):
    sp.handle_classified_submit(msg)

# ============================================================
#  VAMPIRE COMMANDS
# ============================================================
@bot.message_handler(commands=["bite"])
@gate
def cmd_bite(msg):
    vp.handle_bite(msg)

@bot.message_handler(commands=["feed"])
@gate
def cmd_feed(msg):
    vp.handle_feed(msg)

@bot.message_handler(commands=["vampire"])
@gate
def cmd_vampire(msg):
    vp.handle_vampire_status(msg)

@bot.message_handler(commands=["court"])
@gate
def cmd_court(msg):
    vp.handle_court(msg)

@bot.message_handler(commands=["familiar"])
@gate
def cmd_familiar(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "name":
        vp.handle_familiar_name(msg)
    elif len(args) > 1 and args[1].lower() == "revive":
        vp.handle_familiar_revive(msg)
    else:
        vp.handle_familiar(msg)

@bot.message_handler(commands=["alchemy"])
@gate
def cmd_alchemy(msg):
    vp.handle_alchemy_brew(msg)

@bot.message_handler(commands=["bloodtype"])
@gate
def cmd_bloodtype(msg):
    vp.handle_bloodtype(msg)

@bot.message_handler(commands=["ball"])
@gate
def cmd_ball(msg):
    vp.handle_ball_attend(msg)

@bot.message_handler(commands=["turnvampire"])
def cmd_turnvampire(msg):
    if msg.from_user.id != config.OWNER_ID:
        bot.reply_to(msg, "❌ Owner only."); return
    args = msg.text.split()
    if len(args) < 2 or not args[1].startswith("@"):
        bot.reply_to(msg, "❌ Usage: <code>/turnvampire @username</code>"); return
    target = db.get_player_by_username(args[1])
    if not target:
        bot.reply_to(msg, "❌ Player not found."); return
    if target.get("is_vampire"):
        bot.reply_to(msg, f"❌ {target['first_name']} is already a vampire."); return
    db.update_player(target["user_id"], {
        "is_vampire":      True,
        "vampire_level":   1,
        "last_fed":        db.now_utc(),
        "bites_given":     0,
        "blood_shards":    db.get_player(target["user_id"]).get("blood_shards", 0),
    })
    link = r.clickable(target["user_id"], target["first_name"])
    bot.reply_to(msg, f"🧛 {link} has been turned by the Owner.")
    try:
        bot.send_message(target["user_id"],
            f"{config.BOT_TAG}\n\n"
            f"🩸 <b>You have been turned into a Vampire!</b>\n{config.DIVIDER}\n\n"
            f"Turned by: <b>the Owner</b>\n\n"
            f"You now have access to:\n"
            f"🌑 /court — Vampire Court\n"
            f"🦇 /familiar — Your bat companion\n"
            f"💉 /alchemy — Blood Alchemy\n"
            f"🌹 /ball — Crimson Ball\n\n"
            f"⚠️ <i>Use /feed @someone every 24h or you'll revert to human.</i>\n"
            f"🩸 <i>Bite others with /bite @username to spread the covenant.</i>"
        )
    except Exception:
        pass

@bot.message_handler(commands=["beckon"])
@gate
def cmd_beckon(msg):
    uid = msg.from_user.id
    p   = db.get_player(uid)
    if p.get("is_vampire"):
        bot.reply_to(msg, "🧛 You're already a vampire."); return
    link = r.clickable(uid, msg.from_user.first_name)
    uname = f"@{msg.from_user.username}" if msg.from_user.username else msg.from_user.first_name
    bot.reply_to(msg,
        f"🩸 {link} tilts their head and offers their neck...\n\n"
        f"<i>Any vampire can type /bite {uname} to turn them.</i>"
    )

# ============================================================
#  ADVANCED EVENTS — AUCTION / VOID / BLOOD MOON / PERMADEATH
# ============================================================
@bot.message_handler(commands=["auction"])
@gate
def cmd_auction(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "history":
        ea.handle_auction_history(msg)
    else:
        ea.handle_auction_status(msg)

@bot.message_handler(commands=["startauction"])
def cmd_startauction(msg):
    if not r.is_sudo(msg.from_user.id):
        bot.reply_to(msg, "❌ Sudo only."); return
    args = msg.text.split(maxsplit=3)
    if len(args) < 3:
        bot.reply_to(msg, "Usage: /startauction WaifuName Rarity [starting_bid]"); return
    name   = args[1]
    rarity = args[2]
    bid    = int(args[3]) if len(args) > 3 else 100
    result = ea.start_auction(msg.chat.id, name, rarity, bid)
    if "error" in result:
        bot.reply_to(msg, "❌ An auction is already running here.")

@bot.message_handler(commands=["void"])
@gate
def cmd_void(msg):
    args = msg.text.split()
    sub  = args[1].lower() if len(args) > 1 else "status"
    if sub == "enter":
        ea.handle_void_enter(msg)
    elif sub in ["continue", "go"]:
        ea.handle_void_continue(msg)
    elif sub == "retreat":
        ea.handle_void_retreat(msg)
    elif sub == "history":
        ea.handle_void_history(msg)
    else:
        ea.handle_void_status(msg)

@bot.message_handler(commands=["bloodmoon"])
@gate
def cmd_bloodmoon(msg):
    ea.handle_bloodmoon_status(msg)

@bot.message_handler(commands=["triggerbloodmoon"])
def cmd_triggerbloodmoon(msg):
    ea.handle_trigger_bloodmoon(msg)

@bot.message_handler(commands=["permadeath"])
@gate
def cmd_permadeath(msg):
    ea.handle_permadeath_status(msg)

@bot.message_handler(commands=["triggerpermadeath"])
def cmd_triggerpermadeath(msg):
    ea.handle_trigger_permadeath(msg)

# ============================================================
#  ASTRA DARK UNIVERSE COMMANDS
# ============================================================
@bot.message_handler(commands=["hollowhouse", "hollow"])
@gate
def cmd_hollow(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "enter":
        du.handle_hollow_enter(msg)
    else:
        du.handle_hollow_house(msg)

@bot.message_handler(commands=["heartbeat", "pulse"])
@gate
def cmd_heartbeat(msg):
    du.handle_heartbeat(msg)

@bot.message_handler(commands=["loop"])
@gate
def cmd_loop(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "exit":
        du.handle_loop_exit(msg)
    else:
        du.handle_loop_enter(msg)

@bot.message_handler(commands=["frequency"])
@gate
def cmd_frequency(msg):
    du.handle_frequency(msg)

@bot.message_handler(commands=["lastplayer"])
@gate
def cmd_lastplayer(msg):
    du.handle_last_player_claim(msg)

@bot.message_handler(commands=["discover"])
@gate
def cmd_discover(msg):
    du.handle_she_was_always_there(msg)

@bot.message_handler(commands=["unlocklastplayer"])
def cmd_unlocklastplayer(msg):
    if msg.from_user.id != config.OWNER_ID:
        bot.reply_to(msg, "❌ Owner only."); return
    du.unlock_last_player_event()
    bot.reply_to(msg, "💀 The Last Player event has been unlocked.")

# ============================================================
#  LAYER 4 — HORROR EVENTS
# ============================================================
@bot.message_handler(commands=["bleeding"])
@gate
def cmd_bleeding(msg):
    he.handle_bleeding_gallery(msg)

@bot.message_handler(commands=["signal"])
@gate
def cmd_signal(msg):
    args = msg.text.split(maxsplit=1)
    if len(args) > 1:
        he.handle_signal_submit(msg)
    else:
        he.handle_signal_status(msg)

@bot.message_handler(commands=["triggersignal"])
def cmd_triggersignal(msg):
    he.handle_trigger_signal(msg)

@bot.message_handler(commands=["stalker"])
@gate
def cmd_stalker(msg):
    he.handle_stalker_status(msg)

@bot.message_handler(commands=["mirrorworld"])
@gate
def cmd_mirrorworld(msg):
    he.handle_mirror_world(msg)

@bot.message_handler(commands=["carnival"])
@gate
def cmd_carnival(msg):
    he.handle_carnival_enter(msg)

@bot.message_handler(commands=["infection"])
@gate
def cmd_infection(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "cure":
        he.handle_infection_cure(msg)
    else:
        he.handle_infection_status(msg)

@bot.message_handler(commands=["triggerinfection"])
def cmd_triggerinfection(msg):
    he.handle_trigger_infection(msg)

@bot.message_handler(commands=["laststand"])
def cmd_laststand(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "resolve":
        he.handle_laststand_resolve(msg)
    else:
        he.handle_laststand_start(msg)

# ============================================================
#  OPERATION CHIMERA · COFFIN VAULT · THE DREAMING
# ============================================================
@bot.message_handler(commands=["chimera"])
@gate
def cmd_chimera(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "start":
        ex.handle_chimera_start(msg)
    else:
        ex.handle_chimera_status(msg)

@bot.message_handler(commands=["coffin"])
@gate
def cmd_coffin(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].lower() == "haunt":
        ex.handle_coffin_haunt(msg)
    else:
        ex.handle_coffin_vault(msg)

@bot.message_handler(commands=["dreaming"])
@gate
def cmd_dreaming(msg):
    ex.handle_dreaming_status(msg)

@bot.message_handler(commands=["triggerdreaming"])
def cmd_triggerdreaming(msg):
    ex.handle_trigger_dreaming(msg)

# ============================================================
#  UPLOADER COMMANDS
# ============================================================
@bot.message_handler(commands=["upload","up"])
def cmd_upload(msg):   upl.handle_upload(msg)

@bot.message_handler(commands=["edit"])
def cmd_edit(msg):     upl.handle_edit(msg)

@bot.message_handler(commands=["myuploads"])
def cmd_myuploads(msg):upl.handle_myuploads(msg)

# ============================================================
#  SUDO COMMANDS
# ============================================================
@bot.message_handler(commands=["gencode"])
def cmd_gencode(msg):     cd.handle_gencode(msg)

@bot.message_handler(commands=["codes"])
def cmd_codes(msg):       cd.handle_listcodes(msg)

@bot.message_handler(commands=["revokecode"])
def cmd_revoke(msg):      cd.handle_revokecode(msg)

# ============================================================
#  OWNER COMMANDS
# ============================================================
@bot.message_handler(commands=["setmedia"])
def cmd_setmedia(msg):    adm.handle_setmedia(msg)

@bot.message_handler(commands=["setstick"])
def cmd_setstick(msg):    adm.handle_setstick(msg)

@bot.message_handler(commands=["clearmedia"])
def cmd_clearmedia(msg):  adm.handle_clearmedia(msg)

@bot.message_handler(commands=["clearstick"])
def cmd_clearstick(msg):  adm.handle_clearstick(msg)

@bot.message_handler(commands=["stats"])
def cmd_stats(msg):       adm.handle_stats(msg)

@bot.message_handler(commands=["amode"])
def cmd_amode(msg):       adm.handle_amode(msg)

@bot.message_handler(commands=["setsupport"])
def cmd_setsupport(msg):  adm.handle_setsupport(msg)

@bot.message_handler(commands=["setupdate"])
def cmd_setupdate(msg):   adm.handle_setupdate(msg)

@bot.message_handler(commands=["togglejoin"])
def cmd_togglejoin(msg):  adm.handle_togglejoin(msg)

@bot.message_handler(commands=["broadcast"])
def cmd_broadcast(msg):   adm.handle_broadcast(msg)

@bot.message_handler(commands=["reset"])
def cmd_reset(msg):       adm.handle_reset(msg)

@bot.message_handler(commands=["kill_bal"])
def cmd_kill_bal(msg):    adm.handle_kill_bal(msg)

@bot.message_handler(commands=["kill_char"])
def cmd_kill_char(msg):   adm.handle_kill_char(msg)

@bot.message_handler(commands=["addsudo"])
def cmd_addsudo(msg):     adm.handle_add_sudo(msg)

@bot.message_handler(commands=["adduploader"])
def cmd_adduploader(msg): adm.handle_add_uploader(msg)

@bot.message_handler(commands=["adddev"])
def cmd_adddev(msg):      adm.handle_add_dev(msg)

@bot.message_handler(commands=["rm_sudo"])
def cmd_rm_sudo(msg):     adm.handle_rm_sudo(msg)

@bot.message_handler(commands=["rm_uploader"])
def cmd_rm_uploader(msg): adm.handle_rm_uploader(msg)

@bot.message_handler(commands=["rm_dev"])
def cmd_rm_dev(msg):      adm.handle_rm_dev(msg)

@bot.message_handler(commands=["roles"])
def cmd_roles(msg):       adm.handle_list_roles(msg)

# ============================================================
#  /help
# ============================================================
@bot.message_handler(commands=["help"])
@gate
def cmd_help(msg):
    role      = r.get_role(msg.from_user.id)
    user_link = r.clickable(msg.from_user.id, msg.from_user.first_name)
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("💰 Economy",  callback_data="help_economy"),
        InlineKeyboardButton("🎰 Spin",     callback_data="help_spin"),
        InlineKeyboardButton("🃏 Cards",    callback_data="help_cards"),
        InlineKeyboardButton("👁️ Horror",   callback_data="help_horror"),
        InlineKeyboardButton("🧛 Vampire",  callback_data="help_vampire"),
        InlineKeyboardButton("🔐 Spy",      callback_data="help_spy"),
        InlineKeyboardButton("⚡ Events",    callback_data="help_events"),
    )
    bot.reply_to(msg,
        f"{config.BOT_TAG}\n\n"
        f"📖 <b>Help</b>\n{config.DIVIDER}\n\n"
        f"👤 {user_link} · {r.role_badge(role)}\n\n"
        f"<i>Select a category:</i>",
        reply_markup=kb
    )

# Commands shown as blue tappable — just write /cmd in plain text
# Telegram auto-highlights any /command as a blue tappable link

HELP_TEXTS = {
    "economy": (
        "💰 <b>Economy</b>\n"
        f"{config.DIVIDER}\n\n"
        "/wallet — Your full balance\n"
        "/wallet @user — View someone's balance\n"
        "/daily — Claim daily reward\n"
        "/streak — Streak progress\n"
        "/transfer 🪙 500 @user — Send coins\n"
        "/transfer 🌀 100 @user — Send myst\n"
        "/exchange — Convert coins ↔ myst\n"
        "/gift @user 🪙 100 — Gift currency\n"
        "/redeem ASTRA-XXXX — Redeem a code\n"
        "/shop — Main shop\n"
        "/wshop — Waifu shop\n"
        "/curse @user mild — Curse someone\n"
        "/exorcise — Remove your curse (🌀150)\n"
        "/profile — Your profile\n"
        "/leaderboard — Top collectors"
    ),
    "spin": (
        "🎰 <b>Spin</b>\n"
        f"{config.DIVIDER}\n\n"
        "/spin — Open spin menu\n"
        "/pity — Check pity counter\n"
        "/daily — Earn spin tokens\n\n"
        "🎯 <i>15 rarity tiers</i>\n"
        "🎯 <i>Pity resets at 30 spins</i>\n"
        "🔥 <i>3 Epic wins = Fever Mode</i>"
    ),
    "cards": (
        "🃏 <b>Cards & Collection</b>\n"
        f"{config.DIVIDER}\n\n"
        "/collection — Your harem\n"
        "/collection @user — View someone's harem\n"
        "/grab — Claim a spawned waifu\n"
        "/fav — Check your favourite\n"
        "/fav 0012 — Set fav by character ID\n"
        "/find 0012 — Find character by ID\n"
        "/cfind Name — Find by name\n"
        "/rarity — Characters per rarity\n"
        "/fragments [waifu] — Fragment progress\n"
        "/altar — Fuse duplicate cards\n"
        "/trade @user WaifuName — Trade a card"
    ),
    "horror": (
        "👁️ <b>Horror</b>\n"
        f"{config.DIVIDER}\n\n"
        "/escape join — Join horror escape\n"
        "/escape status — Room + corruption %\n"
        "/escape revealagent — Reveal double agent\n"
        "/corruption — Corrupted card gallery\n"
        "/bleeding — Bleeding portrait gallery\n"
        "/signal — Check Signal Lost event\n"
        "/signal [answer] — Submit decoded clue\n"
        "/stalker — Check stalker activity\n"
        "/mirrorworld — Enter mirror world (🔐2)\n"
        "/carnival — Visit the carnival\n"
        "/infection — Check infection status\n"
        "/infection cure — Cure yourself (🌀100)"
    ),
    "vampire": (
        "🧛 <b>Vampire</b>\n"
        f"{config.DIVIDER}\n\n"
        "/bite @user — Turn someone (🩸10)\n"
        "/vampire — Hunger + level\n"
        "/feed @user — Drain spin token (🩸5)\n"
        "/court — View + challenge lords\n"
        "/familiar — Your bat companion\n"
        "/familiar name X — Rename familiar\n"
        "/familiar revive — Revive (🩸20)\n"
        "/bloodtype — Blood type inventory\n"
        "/alchemy — Brew 4 blood types → waifu\n"
        "/ball — Crimson Ball (🌌 ticket)\n\n"
        "⚠️ <i>Feed every 24h or revert to human</i>"
    ),
    "spy": (
        "🔐 <b>Spy Agency</b>\n"
        f"{config.DIVIDER}\n\n"
        "/agency — Rank + status\n"
        "/agency join — Join the agency\n"
        "/mission — Active mission\n"
        "/mission complete — Submit mission\n"
        "/deadrop CODE — Submit dead drop\n"
        "/mark @user — Bounty (Phantom+, 🔐3)\n"
        "/dossier @user — Intel (Phantom+, 🔐2)\n"
        "/classified [guess] — Hidden waifu (Specter)\n"
        "/chimera — Operation Chimera status\n"
        "/chimera start — Start mission (🌌 ticket)\n"
        "/coffin — View ghost vault\n"
        "/dreaming — Check The Dreaming\n\n"
        "🎖️ <i>Recruit → Shadow → Ghost → Phantom → Specter</i>"
    ),
    "events": (
        "⚡ <b>Events</b>\n"
        f"{config.DIVIDER}\n\n"
        "/auction — Current auction\n"
        "/auction history — Past auctions\n\n"
        "/void enter — Enter the Void (🔐1)\n"
        "/void continue — Go deeper\n"
        "/void retreat — Leave safely\n"
        "/void status — Current run\n"
        "/void history — Past runs\n\n"
        "/bloodmoon — Blood Moon status\n"
        "/permadeath — Permadeath Week status\n\n"
        "/hollow — Hollow House\n"
        "/heartbeat — Server pulse\n"
        "/loop enter — The Loop\n"
        "/loop exit [answer] — Break the loop\n"
        "/frequency — Hidden signal\n"
        "/discover [name] — Find the hidden waifu\n\n"
        "⚠️ <i>Void + Permadeath can destroy cards</i>"
    ),
    "uploader": (
        "📤 <b>Uploader</b>\n"
        f"{config.DIVIDER}\n\n"
        "/upload Name | Anime | Rarity#\n"
        "→ Reply to a photo or video\n\n"
        "/edit id | field | value\n"
        "→ Fields: name · anime · rarity\n\n"
        "/myuploads — Your recent uploads"
    ),
    "sudo": (
        "🛡️ <b>Sudo</b>\n"
        f"{config.DIVIDER}\n\n"
        "/gencode coin 500\n"
        "/gencode myst 200 10\n"
        "/gencode blood 100\n"
        "/gencode soul 50\n"
        "/gencode key 5\n"
        "/gencode char 0012\n"
        "/gencode ticket celestial\n"
        "/codes — View active codes\n"
        "/revokecode CODE — Revoke code\n"
        "/startauction Name Rarity [bid]\n"
        "/laststand WaifuName\n"
        "/laststand resolve"
    ),
    "owner": (
        "👑 <b>Owner</b>\n"
        f"{config.DIVIDER}\n\n"
        "/stats — Bot statistics\n"
        "/amode — Access mode\n"
        "/broadcast — Broadcast message\n"
        "/reset — Wipe all data\n"
        "/kill_bal — Zero all balances\n"
        "/kill_char — Delete all cards\n"
        "/addsudo · /rm_sudo\n"
        "/adduploader · /rm_uploader\n"
        "/adddev · /rm_dev · /roles\n"
        "/setmedia · /setstick\n"
        "/setsupport · /setupdate\n"
        "/togglejoin · /gb_rarity\n"
        "/gb_group · /setspawn\n"
        "/togglespawn · /forcespawn\n"
        "/srarity · /setcost\n"
        "/triggerbloodmoon · /triggerpermadeath\n"
        "/triggersignal · /triggerinfection\n"
        "/triggerdreaming · /unlocklastplayer"
    ),
}

@bot.callback_query_handler(func=lambda c: c.data.startswith("help_"))
def cb_help(call):
    cat = call.data.replace("help_", "")
    if cat in ["main", "back"]:
        role      = r.get_role(call.from_user.id)
        user_link = r.clickable(call.from_user.id, call.from_user.first_name)
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton("💰 Economy",  callback_data="help_economy"),
            InlineKeyboardButton("🎰 Spin",     callback_data="help_spin"),
            InlineKeyboardButton("🃏 Cards",    callback_data="help_cards"),
            InlineKeyboardButton("👁️ Horror",   callback_data="help_horror"),
            InlineKeyboardButton("🧛 Vampire",  callback_data="help_vampire"),
            InlineKeyboardButton("🔐 Spy",      callback_data="help_spy"),
            InlineKeyboardButton("⚡ Events",    callback_data="help_events"),
        )
        try:
            bot.edit_message_text(
                f"{config.BOT_TAG}\n\n"
                f"📖 <b>Help</b>\n{config.DIVIDER}\n\n"
                f"👤 {user_link} · {r.role_badge(role)}\n\n"
                f"<i>Select a category:</i>",
                call.message.chat.id, call.message.message_id,
                reply_markup=kb
            )
        except Exception:
            pass
        bot.answer_callback_query(call.id)
        return

    text = HELP_TEXTS.get(cat)
    if not text:
        bot.answer_callback_query(call.id, "❓ Unknown category."); return

    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("◀ Back", callback_data="help_back"))
    try:
        bot.edit_message_text(
            f"{config.BOT_TAG}\n\n{text}",
            call.message.chat.id, call.message.message_id,
            reply_markup=kb
        )
    except Exception:
        pass
    bot.answer_callback_query(call.id)

# ============================================================
#  MESSAGE COUNTER — triggers spawn in group chats
# ============================================================
@bot.message_handler(func=lambda m: m.chat.type in ["group","supergroup"] and m.text and not m.text.startswith("/"))
def msg_counter(msg):
    spw.increment_message_count(msg.chat.id)

# ============================================================
#  SPAWN & GRAB COMMANDS
# ============================================================
@bot.message_handler(commands=["grab"])
@gate
def cmd_grab(msg):
    spw.handle_grab(msg)

@bot.message_handler(commands=["collection"])
@gate
def cmd_collection(msg):
    args = msg.text.split()
    if len(args) > 1 and args[1].startswith("@"):
        target = db.get_player_by_username(args[1])
        if not target:
            bot.reply_to(msg, "❌ Player not found."); return
        col.handle_collection(
            msg, target["user_id"],
            requester_id=msg.from_user.id,
            requester_name=msg.from_user.first_name
        )
    else:
        col.handle_collection(
            msg,
            requester_id=msg.from_user.id,
            requester_name=msg.from_user.first_name
        )

@bot.message_handler(commands=["fav"])
@gate
def cmd_fav(msg):
    spw.handle_fav(msg)

@bot.message_handler(commands=["rarity"])
@gate
def cmd_rarity(msg):
    spw.handle_rarity_count(msg)

@bot.message_handler(commands=["find"])
@gate
def cmd_find(msg):
    spw.handle_find(msg)

@bot.message_handler(commands=["cfind"])
@gate
def cmd_cfind(msg):
    spw.handle_cfind(msg)

@bot.message_handler(commands=["setspawn"])
def cmd_setspawn(msg):
    spw.handle_setspawn(msg)

@bot.message_handler(commands=["togglespawn"])
def cmd_togglespawn(msg):
    spw.handle_togglespawn(msg)

@bot.message_handler(commands=["forcespawn"])
def cmd_forcespawn(msg):
    spw.handle_forcespawn(msg)

@bot.message_handler(commands=["gb_rarity"])
def cmd_gb_rarity(msg):
    spw.handle_gb_rarity(msg)

@bot.message_handler(commands=["gb_group"])
def cmd_gb_group(msg):
    spw.handle_gb_group(msg)

@bot.message_handler(commands=["srarity"])
def cmd_srarity(msg):
    ws.handle_srarity(msg)

@bot.message_handler(commands=["setcost"])
def cmd_setcost(msg):
    ws.handle_setcost(msg)

@bot.message_handler(commands=["wshop"])
@gate
def cmd_wshop(msg):
    ws.handle_wshop(msg)

# ── Unknown command ──────────────────────────────────────────
@bot.message_handler(commands=[
    "start","help","wallet","bal","daily","streak","transfer","exchange",
    "redeem","shop","wshop","gift","curse","exorcise","profile","leaderboard",
    "spin","pity","collection","grab","fav","find","cfind","rarity","fragments",
    "altar","trade","dna","escape","corruption","bleeding","signal","stalker",
    "mirrorworld","carnival","infection","agency","mission","deadrop","mark",
    "dossier","classified","chimera","coffin","dreaming","bite","vampire","feed",
    "court","familiar","bloodtype","alchemy","ball","turnvampire","beckon",
    "auction","void","bloodmoon","permadeath","hollow","hollowhouse","heartbeat",
    "pulse","loop","frequency","discover","lastplayer","play","setspawn",
    "togglespawn","forcespawn","gb_rarity","gb_group","srarity","setcost",
    "amode","stats","broadcast","reset","kill_bal","kill_char","addsudo",
    "rm_sudo","adduploader","rm_uploader","adddev","rm_dev","roles","setmedia",
    "setstick","clearmedia","clearstick","setsupport","setupdate","togglejoin",
    "gencode","codes","revokecode","upload","edit","myuploads","startauction",
    "laststand","triggerbloodmoon","triggerpermadeath","triggersignal",
    "triggerinfection","triggerdreaming","unlocklastplayer",
])
def cmd_known_passthrough(msg):
    pass  # all known cmds handled above — stops unknown handler firing on them

@bot.message_handler(func=lambda m: m.text and m.text.startswith("/"))
def cmd_unknown(msg):
    bot.reply_to(msg, "❓ Unknown command. Use /help")

# ============================================================
#  STARTUP
# ============================================================
if __name__ == "__main__":
    print("🌀 Astra Waifu Bot starting...")
    db.create_indexes()
    adm.register_admin_callbacks()
    col.register_collection_callbacks()
    sh.register_shop_callbacks()
    hr.register_horror_callbacks()
    sp.register_spy_callbacks()
    vp.register_vampire_callbacks()
    ea.register_advanced_callbacks()
    du.register_dark_universe_callbacks()
    he.register_horror_events_callbacks()
    ex.register_extra_systems_callbacks()
    spw.register_spawn_callbacks()
    ws.register_wshop_callbacks()
    ic.register_inline_handlers()
    print("✅ Ready")
    print(f"✅ Owner: {config.OWNER_ID}")
    print("🔁 Polling...")
    bot.infinity_polling(timeout=30, long_polling_timeout=20)
