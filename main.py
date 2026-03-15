import telebot, razorpay, json, os, uuid, time, random
from telebot import types
from datetime import datetime, timedelta

# --- CONFIG ---
TOKEN = "8605579853:AAGQMIxX30j93GPpH7RnDlBrGvU_ieur7wA"
RZP_ID = "rzp_test_SR49M7WzYgNEca"
RZP_SEC = "nQK3qocixBFneDLbn5uHMb5y"
ADMIN_ID = 7004552573
DB_FILE = "army_final_db.json"

bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=20)
rzp = razorpay.Client(auth=(RZP_ID, RZP_SEC))

# --- DATABASE ---
def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": {}, "coupons": {"Basic 1": [], "Basic 2": [], "Basic 5": []}, "orders": {}}
    try:
        with open(DB_FILE, 'r') as f: return json.load(f)
    except: return {"users": {}, "coupons": {"Basic 1": [], "Basic 2": [], "Basic 5": []}, "orders": {}}

def save_db(data):
    with open(DB_FILE, 'w') as f: json.dump(data, f, indent=4)

# --- MENU ---
def main_menu():
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.add(types.InlineKeyboardButton("🛍️ SHOP", callback_data="shop"),
           types.InlineKeyboardButton("📊 STOCK", callback_data="stock"))
    mk.add(types.InlineKeyboardButton("👥 REFER", callback_data="refer"),
           types.InlineKeyboardButton("📜 HISTORY", callback_data="history"))
    mk.add(types.InlineKeyboardButton("💰 REDEEM", callback_data="redeem"),
           types.InlineKeyboardButton("🎡 SPIN", callback_data="spin_info"))
    mk.add(types.InlineKeyboardButton("👨‍💻 ADMIN", url="https://t.me/INPUT03"))
    return mk

@bot.message_handler(commands=['start'])
def start(m):
    uid = str(m.chat.id); db = load_db()
    if uid not in db['users']:
        db['users'][uid] = {"coins": 0, "history": [], "last_spin": "", "active_discount": None, "refs": 0}
        save_db(db)
    bot.send_message(uid, "🔱 **INPUT ARMY - GLORY SHOP PRO**", reply_markup=main_menu(), parse_mode="Markdown")

# --- CALLBACK HANDLERS (Sare Buttons Fix) ---
@bot.callback_query_handler(func=lambda c: True)
def callback_master(c):
    uid = str(c.message.chat.id); db = load_db(); mid = c.message.id
    bot.answer_callback_query(c.id) # Important: Isse button loading circle rukta hai

    # 1. HISTORY BUTTON FIX
    if c.data == "history":
        user_history = db['users'][uid].get('history', [])
        if not user_history:
            txt = "📜 **YOUR HISTORY**\n\nAbhi tak koi order nahi kiya gaya hai."
        else:
            txt = "📜 **YOUR LAST 10 ORDERS**\n\n"
            for i in user_history[-10:]:
                status_icon = "✅" if "SUCCESS" in i['status'] else "⏳"
                txt += f"{status_icon} `ID: {i['oid']}`\n💰 Amt: ₹{i['amt']} | {i['date']}\n\n"
        bot.edit_message_text(txt, uid, mid, reply_markup=main_menu(), parse_mode="Markdown")

    # 2. SPIN INFO & SPIN NOW FIX
    elif c.data == "spin_info":
        txt = "🎡 **DAILY SPIN**\n\nRewards:\n• 5-20 Coins\n• 3%, 5%, 7% Discounts (24h)\n• Try Again"
        mk = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🌀 SPIN NOW", callback_data="do_spin"))
        mk.add(types.InlineKeyboardButton("🔙 BACK", callback_data="home"))
        bot.edit_message_text(txt, uid, mid, reply_markup=mk, parse_mode="Markdown")

    elif c.data == "do_spin":
        today = datetime.now().strftime("%Y-%m-%d")
        if db['users'][uid].get('last_spin') == today:
            bot.send_message(uid, "❌ Aaj ka spin pura ho gaya! Kal 11:59 PM ke baad try karein.")
            return

        # Animation logic
        bot.edit_message_text("🎡 Spinning... [ ⏳ ]", uid, mid)
        time.sleep(1)
        bot.edit_message_text("🎡 Spinning... [ ⌛ ]", uid, mid)
        time.sleep(1)

        rewards = [("5 Coins", "c5"), ("10 Coins", "c10"), ("20 Coins", "c20"), 
                   ("3% OFF", "d3"), ("5% OFF", "d5"), ("7% OFF", "d7"), ("Try Again", "fail")]
        res_name, res_id = random.choice(rewards)
        
        db['users'][uid]['last_spin'] = today
        if res_id.startswith("c"):
            db['users'][uid]['coins'] += int(res_id[1:])
        elif res_id.startswith("d"):
            expiry = (datetime.now() + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
            db['users'][uid]['active_discount'] = {"val": int(res_id[1:]), "exp": expiry}
        
        save_db(db)
        bot.edit_message_text(f"🎡 **RESULT:** {res_name}!\n\nDatabase updated.", uid, mid, reply_markup=main_menu(), parse_mode="Markdown")

    # 3. OTHER BUTTONS
    elif c.data == "home":
        bot.edit_message_text("🔱 **MAIN MENU**", uid, mid, reply_markup=main_menu(), parse_mode="Markdown")
    
    elif c.data == "stock":
        s = db['coupons']; u = db['users'][uid]
        txt = f"🪙 **Coins: {u['coins']}**\n\n🛒 **Stock:**\n┕ Basic 1: `{len(s['Basic 1'])}` \n┕ Basic 2: `{len(s['Basic 2'])}` \n┕ Basic 5: `{len(s['Basic 5'])}` "
        bot.edit_message_text(txt, uid, mid, reply_markup=main_menu(), parse_mode="Markdown")

# --- AUTO-RESTART SYSTEM ---
if __name__ == "__main__":
    bot.remove_webhook()
    print("Bot is alive...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            time.sleep(5)
