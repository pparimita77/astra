# ============================================================
#  ASTRA WAIFU BOT — admin.py
#  Owner · Sudo · Role management · Kill/Reset · Access mode
# ============================================================

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime, timezone

import config
import database as db
import roles as r

bot: telebot.TeleBot = None
settings_col = db.db["bot_settings"]

# ============================================================
#  SETTINGS
# ============================================================
def get_settings() -> dict:
    s = settings_col.find_one({"_id": "main"})
    if not s:
        s = {
            "_id": "main",
            "start_media": None,
            "start_media_type": None,
            "start_sticker": None,
            "access_mode": "all",
            "support_group": config.SUPPORT_GROUP,
            "update_group":  config.UPDATE_GROUP,
            "forced_join":   True,
        }
        settings_col.insert_one(s)
    return s

def update_setting(key, value):
    settings_col.update_one({"_id": "main"}, {"$set": {key: value}}, upsert=True)

# ============================================================
#  ACCESS MODE
# ============================================================
def check_access(uid: int) -> bool:
    if uid == config.OWNER_ID: return True
    mode = get_settings().get("access_mode", "all")
    if mode == "all":   return True
    if mode == "dev":   return r.is_dev(uid)
    if mode == "owner": return False
    return False

def access_denied_text(uid: int) -> str:
    mode = get_settings().get("access_mode", "all")
    if mode == "owner":
        return "🔒 <b>Bot is in Owner-Only mode.</b>\n<i>Under maintenance. Come back soon.</i>"
    if mode == "dev":
        return "🛠️ <b>Bot is in Developer mode.</b>\n<i>Access restricted to developers only.</i>"
    return "🔒 Access restricted."

# ============================================================
#  FORCED JOIN
# ============================================================
def check_forced_join(uid: int) -> bool:
    if uid == config.OWNER_ID: return True
    s = get_settings()
    if not s.get("forced_join", True): return True
    for key in ["support_group", "update_group"]:
        grp = s.get(key)
        if grp:
            try:
                m = bot.get_chat_member(grp, uid)
                if m.status in ["left", "kicked", "banned"]:
                    return False
            except Exception:
                pass
    return True

def forced_join_keyboard() -> InlineKeyboardMarkup:
    s  = get_settings()
    kb = InlineKeyboardMarkup(row_width=1)
    if s.get("support_group"):
        kb.add(InlineKeyboardButton("💬 Join Support Group",
               url=f"https://t.me/{s['support_group'].lstrip('@')}"))
    if s.get("update_group"):
        kb.add(InlineKeyboardButton("📢 Join Update Channel",
               url=f"https://t.me/{s['update_group'].lstrip('@')}"))
    kb.add(InlineKeyboardButton("✅ I've Joined — Verify", callback_data="verify_join"))
    return kb

# ============================================================
#  SEND START MESSAGE (sticker → media → text)
# ============================================================
def send_start_message(chat_id: int, text: str, kb: InlineKeyboardMarkup):
    s = get_settings()
    if s.get("start_sticker"):
        try: bot.send_sticker(chat_id, s["start_sticker"])
        except Exception: pass
    mid  = s.get("start_media")
    mtyp = s.get("start_media_type")
    if mid and mtyp:
        try:
            if mtyp == "photo":
                bot.send_photo(chat_id, mid, caption=text, reply_markup=kb, parse_mode="HTML")
            elif mtyp == "video":
                bot.send_video(chat_id, mid, caption=text, reply_markup=kb, parse_mode="HTML")
            elif mtyp == "animation":
                bot.send_animation(chat_id, mid, caption=text, reply_markup=kb, parse_mode="HTML")
            return
        except Exception: pass
    bot.send_message(chat_id, text, reply_markup=kb, parse_mode="HTML")

# ============================================================
#  OWNER — MEDIA / STICKER
# ============================================================
def handle_setmedia(msg):
    if not _owner(msg): return
    rep = msg.reply_to_message
    if not rep:
        bot.reply_to(msg, "❌ Reply to a photo/video/GIF with /setmedia"); return
    if rep.photo:       fid, mt = rep.photo[-1].file_id, "photo"
    elif rep.video:     fid, mt = rep.video.file_id,     "video"
    elif rep.animation: fid, mt = rep.animation.file_id, "animation"
    else: bot.reply_to(msg, "❌ Only photo, video or GIF."); return
    update_setting("start_media", fid)
    update_setting("start_media_type", mt)
    bot.reply_to(msg, f"✅ Start media set! Type: <code>{mt}</code>")

def handle_setstick(msg):
    if not _owner(msg): return
    rep = msg.reply_to_message
    if not rep or not rep.sticker:
        bot.reply_to(msg, "❌ Reply to a sticker with /setstick"); return
    update_setting("start_sticker", rep.sticker.file_id)
    bot.reply_to(msg, "✅ Start sticker set!")

def handle_clearmedia(msg):
    if not _owner(msg): return
    update_setting("start_media", None)
    update_setting("start_media_type", None)
    bot.reply_to(msg, "✅ Start media cleared.")

def handle_clearstick(msg):
    if not _owner(msg): return
    update_setting("start_sticker", None)
    bot.reply_to(msg, "✅ Start sticker cleared.")

def handle_setsupport(msg):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) < 2: bot.reply_to(msg, "Usage: /setsupport @group"); return
    update_setting("support_group", args[1])
    bot.reply_to(msg, f"✅ Support group: <code>{args[1]}</code>")

def handle_setupdate(msg):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) < 2: bot.reply_to(msg, "Usage: /setupdate @channel"); return
    update_setting("update_group", args[1])
    bot.reply_to(msg, f"✅ Update channel: <code>{args[1]}</code>")

def handle_togglejoin(msg):
    if not _owner(msg): return
    s  = get_settings()
    nv = not s.get("forced_join", True)
    update_setting("forced_join", nv)
    bot.reply_to(msg, f"Forced Join: <b>{'ON ✅' if nv else 'OFF ❌'}</b>")

# ── /broadcast ───────────────────────────────────────────────
def handle_broadcast(msg):
    if not _owner(msg): return
    rep = msg.reply_to_message
    if not rep:
        bot.reply_to(msg, "❌ Reply to a message to broadcast."); return
    users = list(db.players_col.find({}, {"user_id": 1}))
    bot.reply_to(msg, f"📡 Broadcasting to {len(users)} users...")
    sent = failed = 0
    for u in users:
        try: bot.forward_message(u["user_id"], msg.chat.id, rep.message_id); sent += 1
        except Exception: failed += 1
    bot.reply_to(msg, f"✅ Sent: <b>{sent}</b>  ❌ Failed: <b>{failed}</b>")

# ── /stats ───────────────────────────────────────────────────
def handle_stats(msg):
    if not _owner(msg): return
    total_users  = db.players_col.count_documents({})
    vampires     = db.players_col.count_documents({"is_vampire": True})
    total_cards  = db.cards_col.count_documents({})
    total_chars  = db.chars_col.count_documents({})
    sudos        = len(r.get_all_by_role(config.ROLE_SUDO))
    uploaders    = len(r.get_all_by_role(config.ROLE_UPLOADER))
    devs         = len(r.get_all_by_role(config.ROLE_DEV))
    s            = get_settings()
    text = (
        f"{config.BOT_TAG}\n\n"
        f"<b>📊 Bot Statistics</b>\n{config.DIVIDER}\n\n"
        f"<b>👥 Users</b>\n"
        f"Total        ◇ <b>{total_users:,}</b>\n"
        f"🧛 Vampires  ◇ <b>{vampires:,}</b>\n\n"
        f"<b>🃏 Content</b>\n"
        f"Characters   ◇ <b>{total_chars:,}</b>\n"
        f"Cards Owned  ◇ <b>{total_cards:,}</b>\n\n"
        f"<b>👑 Roles</b>\n"
        f"Sudo         ◇ <b>{sudos}</b>\n"
        f"Uploaders    ◇ <b>{uploaders}</b>\n"
        f"Devs         ◇ <b>{devs}</b>\n\n"
        f"<b>⚙️ System</b>\n"
        f"Access Mode  ◇ <b>{s.get('access_mode','all').upper()}</b>\n"
        f"Forced Join  ◇ <b>{'ON' if s.get('forced_join') else 'OFF'}</b>\n\n"
        f"<i>{datetime.now(timezone.utc).strftime('%d %b %Y %H:%M')} UTC</i>"
    )
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🔄 Refresh", callback_data="admin_stats"),
        InlineKeyboardButton("⚙️ A-Mode",  callback_data="admin_amode"),
    )
    bot.reply_to(msg, text, reply_markup=kb)

# ── /amode ───────────────────────────────────────────────────
def handle_amode(msg):
    if not _owner(msg): return
    _send_amode(msg.chat.id)

def _send_amode(chat_id, message_id=None):
    mode = get_settings().get("access_mode", "all")
    t    = lambda m: "✅" if mode == m else "◻️"
    kb   = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(f"{t('all')}  🌐 ALL — Everyone can use the bot",    callback_data="amode_all"),
        InlineKeyboardButton(f"{t('dev')}  🛠️ DEV — Only Devs + Owner",           callback_data="amode_dev"),
        InlineKeyboardButton(f"{t('owner')} 👑 OWNER — Only you",                 callback_data="amode_owner"),
    )
    text = (
        f"{config.BOT_TAG}\n\n<b>⚙️ Access Mode</b>\n{config.DIVIDER}\n\n"
        f"Current: <b>{mode.upper()}</b>\n\n"
        f"🌐 ALL — All users\n"
        f"🛠️ DEV — Developers + Owner only\n"
        f"👑 OWNER — Only you (maintenance)"
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=kb, parse_mode="HTML")
            return
        except Exception: pass
    bot.send_message(chat_id, text, reply_markup=kb, parse_mode="HTML")

# ============================================================
#  ROLE MANAGEMENT — Owner only
# ============================================================
def _add_role(msg, role: str):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) < 2:
        bot.reply_to(msg, f"Usage: /add{role} @username or user_id"); return
    target = _resolve(args[1])
    if not target:
        bot.reply_to(msg, "❌ User not found. They must have used /start first."); return
    r.set_role(target["user_id"], target.get("username",""), target["first_name"], role)
    link = r.clickable(target["user_id"], target["first_name"])
    bot.reply_to(msg, f"✅ {link} is now {r.role_badge(role)}.")

def _rm_role(msg, role: str):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) < 2:
        bot.reply_to(msg, f"Usage: /rm_{role} @username or user_id"); return
    target = _resolve(args[1])
    if not target:
        bot.reply_to(msg, "❌ User not found."); return
    if r.get_role(target["user_id"]) != role:
        bot.reply_to(msg, f"❌ This user is not a {role}."); return
    r.remove_role(target["user_id"])
    link = r.clickable(target["user_id"], target["first_name"])
    bot.reply_to(msg, f"✅ Removed {r.role_badge(role)} from {link}.")

def handle_add_sudo(msg):     _add_role(msg, config.ROLE_SUDO)
def handle_add_uploader(msg): _add_role(msg, config.ROLE_UPLOADER)
def handle_add_dev(msg):      _add_role(msg, config.ROLE_DEV)
def handle_rm_sudo(msg):      _rm_role(msg, config.ROLE_SUDO)
def handle_rm_uploader(msg):  _rm_role(msg, config.ROLE_UPLOADER)
def handle_rm_dev(msg):       _rm_role(msg, config.ROLE_DEV)

def handle_list_roles(msg):
    if not _owner(msg): return
    lines = [f"{config.BOT_TAG}\n\n<b>👥 Role List</b>\n{config.DIVIDER}"]
    for role in [config.ROLE_SUDO, config.ROLE_UPLOADER, config.ROLE_DEV]:
        members = r.get_all_by_role(role)
        lines.append(f"\n<b>{r.role_badge(role)}</b> ({len(members)})")
        for m in members:
            link = r.clickable(m["user_id"], m["first_name"])
            un   = f"@{m['username']}" if m.get("username") else ""
            lines.append(f"  • {link} {un}")
        if not members:
            lines.append("  <i>None</i>")
    bot.reply_to(msg, "\n".join(lines))

# ============================================================
#  KILL / RESET — Owner only
# ============================================================

# /reset — wipe everything from all users
def handle_reset(msg):
    if not _owner(msg): return
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("⚠️ YES — Reset All", callback_data="confirm_reset_all"),
        InlineKeyboardButton("❌ Cancel",           callback_data="cancel_action"),
    )
    bot.reply_to(msg,
        f"⚠️ <b>FULL RESET</b>\n\n"
        f"This wipes <b>ALL</b> player data:\n"
        f"Currencies · Cards · Streaks · Tickets\n\n"
        f"<b>Cannot be undone.</b>",
        reply_markup=kb
    )

# /kill_bal — kill balance all or one
def handle_kill_bal(msg):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) >= 2:
        target = _resolve(args[1])
        if not target:
            bot.reply_to(msg, "❌ User not found."); return
        link = r.clickable(target["user_id"], target["first_name"])
        kb   = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"⚠️ Kill Balance", callback_data=f"confirm_kbal_{target['user_id']}"),
            InlineKeyboardButton("❌ Cancel",         callback_data="cancel_action"),
        )
        bot.reply_to(msg, f"⚠️ Kill all currencies for {link}?", reply_markup=kb)
    else:
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton("⚠️ Kill ALL Balances", callback_data="confirm_kbal_all"),
            InlineKeyboardButton("❌ Cancel",             callback_data="cancel_action"),
        )
        bot.reply_to(msg,
            f"⚠️ <b>Kill balance from ALL users?</b>\n"
            f"All currencies → 0\n<b>Cannot be undone.</b>",
            reply_markup=kb
        )

# /kill_char — kill cards all or one
def handle_kill_char(msg):
    if not _owner(msg): return
    args = msg.text.split()
    if len(args) >= 2:
        target = _resolve(args[1])
        if not target:
            bot.reply_to(msg, "❌ User not found."); return
        link = r.clickable(target["user_id"], target["first_name"])
        kb   = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"⚠️ Kill Cards", callback_data=f"confirm_kchar_{target['user_id']}"),
            InlineKeyboardButton("❌ Cancel",       callback_data="cancel_action"),
        )
        bot.reply_to(msg, f"⚠️ Delete all cards for {link}?", reply_markup=kb)
    else:
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton("⚠️ Kill ALL Cards", callback_data="confirm_kchar_all"),
            InlineKeyboardButton("❌ Cancel",          callback_data="cancel_action"),
        )
        bot.reply_to(msg,
            f"⚠️ <b>Delete ALL cards from ALL users?</b>\n<b>Cannot be undone.</b>",
            reply_markup=kb
        )

# ── Actual operations ────────────────────────────────────────
def _zero_balance(uid=None):
    zero = {"coins":0,"myst":0,"blood_shards":0,"soul_dust":0,"encrypted_keys":0}
    if uid: db.players_col.update_one({"user_id": uid}, {"$set": zero})
    else:   db.players_col.update_many({}, {"$set": zero})

def _kill_cards(uid=None):
    if uid:
        db.cards_col.delete_many({"owner_id": uid})
        db.players_col.update_one({"user_id": uid}, {"$set": {"total_cards":0,"collection_score":0}})
    else:
        db.cards_col.delete_many({})
        db.players_col.update_many({}, {"$set": {"total_cards":0,"collection_score":0}})

def _full_reset():
    zero = {
        "coins":0,"myst":0,"blood_shards":0,"soul_dust":0,"encrypted_keys":0,
        "spin_tokens":1,"pity_counter":0,"streak":0,"last_daily":None,
        "total_cards":0,"collection_score":0,
        "tickets":{"summer":0,"winter":0,"celestial":0,"holiday":0,"blood_moon":0,"void_pass":0},
        "is_vampire":False,"is_cursed":False,"spy_rank":None,
    }
    db.players_col.update_many({}, {"$set": zero})
    db.cards_col.delete_many({})

# ============================================================
#  REGISTER CALLBACKS
# ============================================================
def register_admin_callbacks():

    @bot.callback_query_handler(func=lambda c: c.data.startswith("amode_"))
    def cb_amode(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        mode = call.data.replace("amode_", "")
        if mode in ["all","dev","owner"]:
            update_setting("access_mode", mode)
            bot.answer_callback_query(call.id, f"✅ Mode: {mode.upper()}")
            _send_amode(call.message.chat.id, call.message.message_id)

    @bot.callback_query_handler(func=lambda c: c.data == "admin_amode")
    def cb_admin_amode(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        _send_amode(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "admin_stats")
    def cb_admin_stats(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        call.message.from_user = call.from_user
        handle_stats(call.message)
        bot.answer_callback_query(call.id, "✅ Refreshed")

    @bot.callback_query_handler(func=lambda c: c.data == "verify_join")
    def cb_verify(call):
        uid = call.from_user.id
        if check_forced_join(uid):
            bot.answer_callback_query(call.id, "✅ Verified!")
            try: bot.delete_message(call.message.chat.id, call.message.message_id)
            except Exception: pass
            from bot import send_real_start
            send_real_start(call.message.chat.id, call.from_user)
        else:
            bot.answer_callback_query(call.id, "❌ Join both groups first!", show_alert=True)

    # ── Kill / Reset confirmations ───────────────────────────
    @bot.callback_query_handler(func=lambda c: c.data == "confirm_reset_all")
    def cb_reset(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        _full_reset()
        bot.edit_message_text("✅ <b>Full reset complete.</b>",
                              call.message.chat.id, call.message.message_id, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "confirm_kbal_all")
    def cb_kbal_all(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        _zero_balance()
        bot.edit_message_text("✅ <b>All balances wiped.</b>",
                              call.message.chat.id, call.message.message_id, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_kbal_") and c.data != "confirm_kbal_all")
    def cb_kbal_one(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        uid = int(call.data.replace("confirm_kbal_", ""))
        _zero_balance(uid)
        bot.edit_message_text(f"✅ Balance wiped for <code>{uid}</code>.",
                              call.message.chat.id, call.message.message_id, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "confirm_kchar_all")
    def cb_kchar_all(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        _kill_cards()
        bot.edit_message_text("✅ <b>All cards deleted.</b>",
                              call.message.chat.id, call.message.message_id, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_kchar_") and c.data != "confirm_kchar_all")
    def cb_kchar_one(call):
        if call.from_user.id != config.OWNER_ID:
            bot.answer_callback_query(call.id, "❌ Owner only."); return
        uid = int(call.data.replace("confirm_kchar_", ""))
        _kill_cards(uid)
        bot.edit_message_text(f"✅ Cards deleted for <code>{uid}</code>.",
                              call.message.chat.id, call.message.message_id, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "cancel_action")
    def cb_cancel(call):
        bot.edit_message_text("❌ Cancelled.", call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)

# ============================================================
#  UTILS
# ============================================================
def _owner(msg) -> bool:
    if msg.from_user.id != config.OWNER_ID:
        bot.reply_to(msg, "❌ Owner only command.")
        return False
    return True

def _resolve(arg: str) -> dict | None:
    if arg.startswith("@"):
        return db.get_player_by_username(arg)
    try:
        return db.get_player(int(arg))
    except ValueError:
        return None    
