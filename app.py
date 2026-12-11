from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import json
import math
import re
import os
import random
import datetime

CREATORS = "Moaaz and Hassan"
COPYRIGHT_NOTICE = f"© 2026 جميع الحقوق محفوظة لـ {CREATORS} — المساعد الذكي LOD"
MEMORY_FILE = "lod_memory.txt"
CHAT_LOG = []
CURRENT_MODE = "general"  # "cyber" أو "general"
STATS = {
    "messages": 0,
    "cyber_scans": 0,
    "general_answers": 0,
    "math_solved": 0,
}

CYBER_TOPICS = {
    "التصيد": (
        "التصيد الاحتيالي (Phishing):\n"
        "هجوم يعتمد على انتحال صفة جهة موثوقة عبر رسالة أو إيميل أو رابط مزيف لسرقة بيانات الدخول أو الرموز أو الأموال.\n"
        "أهم العلامات: استعجال مفتعل، تهديد بإيقاف الحساب، أو رابط لا يطابق النطاق الرسمي."
    ),
    "الهندسة الاجتماعية": (
        "الهندسة الاجتماعية (Social Engineering):\n"
        "التلاعب النفسي بالبشر لدفعهم لكشف معلومات سرية أو تنفيذ إجراء غير آمن دون كسر تقني مباشر.\n"
        "الوقاية: تحقق من هوية الطرف الطالب للمعلومة عبر قناة رسمية مستقلة."
    ),
    "التشفير": (
        "التشفير (Encryption):\n"
        "تحويل البيانات المقروءة إلى صيغة مشفرة لا يمكن قراءتها إلا بمفتاح مصرح به، لحمايتها أثناء النقل (مثل HTTPS) أو التخزين."
    ),
    "الجدار الناري": (
        "الجدار الناري (Firewall):\n"
        "نظام يراقب حركة الشبكة الداخلة والخارجة ويسمح أو يمنع الاتصال وفق قواعد وسياسات أمان محددة."
    ),
    "برمجيات خبيثة": (
        "البرمجيات الخبيثة (Malware):\n"
        "برامج ضارة مثل الفيروسات وبرامج الفدية وأحصنة طروادة. الوقاية تكون بالتحديث المستمر، تجنب الملفات المشبوهة، والنسخ الاحتياطي."
    ),
    "التحقق بخطوتين": (
        "التحقق بخطوتين (2FA):\n"
        "طبقة أمان إضافية تتطلب رمزاً أو تأكيداً ثانياً بجانب كلمة المرور لتقليل خطر اختراق الحساب."
    ),
}

GENERAL_FACTS = {
    "تأسيس المملكة": (
        "تأسست المملكة العربية السعودية الحديثة على يد الملك عبدالعزيز آل سعود طيب الله ثراه، "
        "وأُعلن توحيدها رسمياً باسم المملكة العربية السعودية في 23 سبتمبر 1932م (الموافق 21 جمادى الأولى 1351هـ)، "
        "بينما يُحتفى بذكرى يوم التأسيس في 22 فبراير استحضاراً لعمق الدولة السعودية منذ تأسيس الإمام محمد بن سعود للدولة السعودية الأولى عام 1727م (1139هـ)."
    ),
    "تأسست المملكة": (
        "تأسست المملكة العربية السعودية الحديثة على يد الملك عبدالعزيز آل سعود طيب الله ثراه، "
        "وأُعلن توحيدها رسمياً باسم المملكة العربية السعودية في 23 سبتمبر 1932م، "
        "بينما يُحتفى بيوم التأسيس في 22 فبراير استحضاراً لتأسيس الدولة السعودية الأولى عام 1727م."
    ),
    "عاصمة السعودية": "عاصمة المملكة العربية السعودية هي مدينة الرياض.",
    "عاصمة المملكة": "عاصمة المملكة العربية السعودية هي مدينة الرياض.",
    "أطول نهر": "يُعد نهر النيل في أفريقيا من أطول أنهار العالم وفق التصنيفات الجغرافية المعتمدة.",
    "أكبر محيط": "المحيط الهادئ هو أكبر محيطات الكرة الأرضية من حيث المساحة والعمق.",
    "أسرع كوكب": "كوكب عطارد هو الأقرب إلى الشمس والأسرع في إتمام دورته حولها.",
    "عدد الكواكب": "يوجد في النظام الشمسي 8 كواكب رئيسية: عطارد، الزهرة، الأرض، المريخ، المشتري، زحل، أورانوس، ونبتون.",
}


def load_memory():
    data = {}
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    if k.strip() and v.strip():
                        data[k.strip()] = v.strip()
    return data


def save_memory(q, a):
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"{q}={a}\n")


def analyze_security(text):
    STATS["cyber_scans"] += 1
    t = text.lower()
    score = 0
    reasons = []

    rules = [
        ("اربح", 2, "وعد بربح أو مكافأة فورية"),
        ("جائزة", 2, "إشعار فوز بجائزة"),
        ("كلمة المرور", 3, "إشارة أو طلب لكلمة المرور"),
        ("الرقم السري", 3, "طلب الرقم السري أو رمز التحقق"),
        ("otp", 3, "ذكر رمز التحقق المؤقت"),
        ("البنك", 2, "ذكر جهة بنكية أو بطاقة"),
        ("تحديث بياناتك", 3, "طلب عاجل لتحديث البيانات"),
        ("تحقق من حسابك", 3, "طلب عاجل للتحقق من الحساب"),
        ("تم إيقاف حسابك", 3, "تهديد بإيقاف أو تعليق الحساب"),
        ("http://", 2, "رابط غير مشفر (HTTP)"),
        ("bit.ly", 2, "رابط مختصر قد يخفي الوجهة"),
        ("عاجل", 1, "أسلوب استعجال"),
    ]

    for word, pts, reason in rules:
        if word in t:
            score += pts
            reasons.append(reason)

    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", t)
    for em in emails:
        domain = em.split("@")[-1]
        if domain in ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com") and any(
            k in t for k in ("بنك", "مصرف", "وزارة", "حكومي", "support", "bank")
        ):
            score += 3
            reasons.append(f"البريد ({em}) يستخدم مزوداً مجانياً ({domain}) بصفة رسمية أو بنكية")
        else:
            reasons.append(f"رصد بريد إلكتروني: {em}")

    if score >= 4:
        level = "خطورة عالية — مؤشرات تصيد احتيالي قوية"
        advice = "لا تفتح أي رابط ولا ترد على الرسالة ولا تشارك أي بيانات أو رموز."
    elif score >= 2:
        level = "تنبيه متوسط — توجد ملاحظات تحتاج تحقق"
        advice = "تحقق من الجهة عبر موقعها أو تطبيقها الرسمي قبل التفاعل."
    else:
        level = "منخفضة — لا توجد مؤشرات خطورة واضحة"
        advice = "النتيجة مطمئنة في الفحص المبدئي، ومع ذلك ابقَ حذراً مع الروابط والبيانات الحساسة."

    reasons_str = " • ".join(reasons) if reasons else "لا توجد أنماط أو كلمات احتيال شائعة."
    return (
        f"[وضع الأمن السيبراني]\n"
        f"التقييم: {level}\n"
        f"المؤشرات: {reasons_str}\n"
        f"التوصية: {advice}"
    )


def solve_math(q):
    text = q.strip()
    compact = re.sub(r"\s+", "", text)
    m = re.fullmatch(
        r"(?:حل|معادلة)?([+-]?\d*(?:\.\d+)?)?[xس](?:([+-]\d+(?:\.\d+)?))?=([+-]?\d+(?:\.\d+)?)",
        compact,
    )
    if m:
        STATS["math_solved"] += 1
        a_s, b_s, c_s = m.groups()
        a = 1.0 if a_s in [None, "", "+"] else (-1.0 if a_s == "-" else float(a_s))
        b = float(b_s) if b_s else 0.0
        c = float(c_s)
        if a == 0:
            return "معامل المجهول يساوي صفراً، فلا يوجد حل وحيد."
        x = (c - b) / a
        return f"حل المعادلة ({a:g}x {'+' if b >= 0 else '-'} {abs(b):g} = {c:g}):\nالناتج: x = {x:g}"

    pts = re.findall(r"\(\s*([+-]?\d+(?:\.\d+)?)\s*[,،]\s*([+-]?\d+(?:\.\d+)?)\s*\)", text)
    if len(pts) >= 2 and ("ميل" in text or "slope" in text.lower()):
        STATS["math_solved"] += 1
        x1, y1 = float(pts[0][0]), float(pts[0][1])
        x2, y2 = float(pts[1][0]), float(pts[1][1])
        if x2 - x1 == 0:
            return "ميل المستقيم غير معرّف (المستقيم رأسي)."
        return f"ميل المستقيم بين ({x1:g}, {y1:g}) و ({x2:g}, {y2:g}) يساوي: {(y2-y1)/(x2-x1):g}"

    if len(pts) >= 2 and ("مسافة" in text or "بعد" in text):
        STATS["math_solved"] += 1
        x1, y1 = float(pts[0][0]), float(pts[0][1])
        x2, y2 = float(pts[1][0]), float(pts[1][1])
        d = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        return f"المسافة بين ({x1:g}, {y1:g}) و ({x2:g}, {y2:g}) تساوي تقريباً: {d:.4g}"

    if len(pts) >= 2 and "منتصف" in text:
        STATS["math_solved"] += 1
        x1, y1 = float(pts[0][0]), float(pts[0][1])
        x2, y2 = float(pts[1][0]), float(pts[1][1])
        return f"نقطة المنتصف بين ({x1:g}, {y1:g}) و ({x2:g}, {y2:g}) هي: ({(x1+x2)/2:g}, {(y1+y2)/2:g})"

    if re.fullmatch(r"[0-9+\-*/().^%\s]+", text) and any(op in text for op in "+-*/^"):
        try:
            expr = text.replace("^", "**")
            if re.fullmatch(r"[0-9+\-*/().*\s]+", expr):
                STATS["math_solved"] += 1
                res = eval(expr, {"__builtins__": None}, {})
                return f"ناتج العملية ({text}) يساوي: {res:g}" if isinstance(res, float) else f"ناتج العملية ({text}) يساوي: {res}"
        except Exception:
            pass

    return None


def answer_cyber(p, low):
    if p.startswith("فحص:"):
        return analyze_security(p[4:].strip())

    for key, info in CYBER_TOPICS.items():
        if key in p:
            STATS["cyber_scans"] += 1
            return f"[وضع الأمن السيبراني]\n{info}"

    if any(k in low for k in ["كلمة مرور", "باسوورد", "password", "اختراق", "هكر", "حماية"]):
        STATS["cyber_scans"] += 1
        return (
            "[وضع الأمن السيبراني]\n"
            "لحماية حساباتك:\n"
            "• استخدم كلمة مرور قوية وفريدة (12 حرفاً فأكثر مع حروف وأرقام ورموز).\n"
            "• فعّل التحقق بخطوتين (2FA) في كل حساب مهم.\n"
            "• لا تضغط على الروابط المستعجلة أو المشبوهة، وافحص أي رسالة هنا بكتابة: فحص: نص الرسالة"
        )

    if any(k in low for k in ["http://", "https://", "@", "بنك", "حسابك", "جائزة", "اربح", "رمز", "بياناتك"]):
        return analyze_security(p)

    return (
        "[وضع الأمن السيبراني]\n"
        "أهلاً بك في قسم الأمن السيبراني! يمكنك:\n"
        "• فحص أي رسالة أو رابط أو إيميل بكتابة: فحص: النص\n"
        "• السؤال عن مفهوم أمني مثل: التصيد، الهندسة الاجتماعية، التشفير، الجدار الناري، التحقق بخطوتين."
    )


def answer_general(p, low):
    STATS["general_answers"] += 1

    # ردود ودية وعفوية على المحبة والشكر والمدح والكلام اليومي
    if any(k in p for k in ["أحبك", "احبك", "أحبّك", "احبّك", "يعطيك العافية", "تسلم", "مشكور", "شكرا", "شكراً", "كفو", "بطل", "رهيب", "ممتاز"]):
        love_replies = [
            "الله يسعدك ويحفظك يا معاذ! وأنا بعد أقدّرك وأحب سوالفك ومشروعك الجميل مع حسن.",
            "تسلم والله يا معاذ، كلامك يفتح النفس! دايم موجود معك نسولف وننجز.",
            "يا هلا بك، أحرجتني بلطفك! نكمل سوالفنا في أي وقت تحب.",
        ]
        return f"[وضع عام وشامل]\n{random.choice(love_replies)}"

    if any(k in p for k in ["تمام", "حلو", "زين", "طيب", "اوكي", "أوكي", "ماشي", "خلاص", "صح", "فعلاً", "فعلا"]):
        casual_replies = [
            "ممتاز! وش نحكي فيه الحين؟",
            "على راحتك، خذ وقتك وأنا معك.",
            "حلو جداً، كمل كلامك ولا يردك شيء.",
        ]
        return f"[وضع عام وشامل]\n{random.choice(casual_replies)}"

    if any(k in p for k in ["زعلان", "طفشان", "ملل", "تعبان", "مضايق", "مهموم"]):
        mood_replies = [
            "سلامتك من الطفش والضيق يا معاذ، فضفض لي إذا حاب أو نسولف بشيء يغيّر جوك.",
            "الله يشرح صدرك ويريح بالك، تحب نفتح موضوع خفيف أو تحكي لي وش شاغلك؟",
        ]
        return f"[وضع عام وشامل]\n{random.choice(mood_replies)}"

    math_ans = solve_math(p)
    if math_ans:
        return f"[وضع عام وشامل]\n{math_ans}"

    for key, fact in GENERAL_FACTS.items():
        if key in p:
            return f"[وضع عام وشامل]\n{fact}"

    if any(k in p for k in ["الوقت", "الساعة", "التاريخ", "اليوم"]):
        now = datetime.datetime.now()
        return f"[وضع عام وشامل]\nالتاريخ والوقت الآن: {now.strftime('%Y-%m-%d')} | الساعة {now.strftime('%I:%M %p')}"

    if any(k in low for k in ["مرحبا", "هلا", "السلام", "اهلا", "أهلا", "كيفك", "اخبارك", "أخبارك", "صباح", "مساء"]):
        return (
            "[وضع عام وشامل]\n"
            "هلا بك والله يا معاذ! أنا بخير وعافية، وأنت وش أخبارك؟\n"
            "نسولف في أي شيء يخطر ببالك، أو اسألني أي سؤال عام مثل متى تأسست المملكة العربية السعودية."
        )

    if any(k in p for k in ["نكتة", "ضحك", "سولف", "عشوائي", "معلومة"]):
        random_picks = [
            "معلومة سريعة: المملكة العربية السعودية تأسست رسمياً كدولة موحدة في 23 سبتمبر 1932م، ويُحتفى بيوم التأسيس في 22 فبراير.",
            "نسولف! وش أكثر شيء مستانس عليه أو تفكر فيه اليوم؟",
            "معلومة سريعة: الماء يتمدد عندما يتجمد، وهذا السبب اللي يخلي الجليد يطفو فوق سطح الماء.",
            "تحب نفتح موضوع عن السيارات، أو التقنية، أو أسئلة عامة منوعة؟",
        ]
        return f"[وضع عام وشامل]\n{random.choice(random_picks)}"

    open_replies = [
        f"وصلني كلامك يا معاذ ({p})! تحب نكمل فيه بشكل عادي ولا تقصد سؤال معين تبغى إجابته؟",
        f"فهمت عليك ({p})، خذ راحتك في السوالف، وإذا عندك سؤال محدد أو معلومة تبغى أحفظها أنا حاضر.",
        f"أهلاً بك في أي كلام تقوله ({p})! وش ودك نطرح من موضوع الحين؟",
    ]
    return f"[وضع عام وشامل]\n{random.choice(open_replies)}"


def generate_reply(prompt):
    global CURRENT_MODE
    STATS["messages"] += 1
    mem = load_memory()
    p = prompt.strip()
    low = p.lower()

    if p in ("مسح", "تنظيف", "clear"):
        CHAT_LOG.clear()
        CHAT_LOG.append(
            (
                "المساعد LOD",
                f"تم تنظيف المحادثة بنجاح. اختر (وضع الأمن السيبراني) أو (وضع عام وشامل) وابدأ.\n{COPYRIGHT_NOTICE}",
            )
        )
        return None

    if p.startswith("تعلم:") and "=" in p:
        k, v = p[5:].split("=", 1)
        if k.strip() and v.strip():
            mem[k.strip()] = v.strip()
            save_memory(k.strip(), v.strip())
            return f"تم حفظ المعلومة في الذاكرة الدائمة:\nالسؤال: {k.strip()}\nالجواب: {v.strip()}"
        return "صيغة الحفظ: تعلم: السؤال = الجواب"

    if any(k in p for k in ["حقوق النشر", "الحقوق", "المالك", "صنعك", "طورك", "برمجك", "من انت", "من أنت"]):
        return f"أنا المساعد LOD، من تطوير وحقوق نشر {CREATORS}.\n{COPYRIGHT_NOTICE}"

    if p in mem:
        return f"من الذاكرة المحفوظة:\n{mem[p]}"

    if CURRENT_MODE == "cyber":
        return answer_cyber(p, low)
    return answer_general(p, low)


if not CHAT_LOG:
    CHAT_LOG.append(
        (
            "المساعد LOD",
            f"أهلاً بك في المساعد LOD!\nاختر من الأعلى بين (وضع الأمن السيبراني) و(وضع عام وشامل) وابدأ سؤالك أو سوالفك.\n{COPYRIGHT_NOTICE}",
        )
    )


def render_page():
    messages_html = ""
    for sender, text in CHAT_LOG:
        safe_text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
        cls = "bot" if sender != "أنت" else "user"
        messages_html += f'<div class="msg {cls}"><div class="msg-head">{sender}</div><div class="msg-body">{safe_text}</div></div>'

    cyber_active = "active" if CURRENT_MODE == "cyber" else ""
    general_active = "active" if CURRENT_MODE == "general" else ""
    mode_label = "وضع الأمن السيبراني" if CURRENT_MODE == "cyber" else "وضع عام وشامل"

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>المساعد LOD | {CREATORS}</title>
<style>
  :root {{
    --bg: #060b14;
    --panel: #0d1628;
    --panel-2: #14223d;
    --border: #21355c;
    --text: #f8fafc;
    --muted: #94a3b8;
    --green: #10b981;
    --green-hi: #34d399;
    --cyan: #38bdf8;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Tahoma, Arial, sans-serif;
    background: radial-gradient(circle at top, #10203d 0%, var(--bg) 68%);
    color: var(--text);
    margin: 0;
    padding: 18px;
    font-size: 18px;
    line-height: 1.7;
  }}
  .app {{
    max-width: 1060px;
    margin: auto;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 20px 48px rgba(0,0,0,0.5);
  }}
  .header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 14px;
    margin-bottom: 16px;
  }}
  .title {{
    margin: 0;
    font-size: 28px;
    color: var(--green-hi);
  }}
  .subtitle {{
    color: var(--muted);
    font-size: 14px;
    margin-top: 3px;
  }}
  .active-mode-badge {{
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: var(--cyan);
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: bold;
  }}
  .mode-switcher {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 12px;
    margin-bottom: 16px;
  }}
  .mode-card {{
    background: var(--panel-2);
    border: 2px solid var(--border);
    border-radius: 14px;
    padding: 14px 16px;
    text-align: right;
    color: var(--text);
    cursor: pointer;
    transition: 0.15s ease;
  }}
  .mode-card:hover {{
    border-color: var(--cyan);
  }}
  .mode-card.active {{
    background: rgba(16, 185, 129, 0.14);
    border-color: var(--green-hi);
  }}
  .mode-name {{
    font-size: 18px;
    font-weight: bold;
    color: var(--green-hi);
    margin-bottom: 4px;
  }}
  .mode-desc {{
    font-size: 14px;
    color: var(--muted);
  }}
  .copyright {{
    background: #09101e;
    border: 1px solid var(--border);
    border-right: 4px solid var(--green);
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 14px;
    font-size: 16px;
  }}
  .chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 14px;
  }}
  .chip {{
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 6px 13px;
    font-size: 14px;
    cursor: pointer;
  }}
  .chip:hover {{
    background: var(--green);
    color: #032218;
    border-color: var(--green);
    font-weight: bold;
  }}
  .chat-box {{
    background: #070c16;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    height: 450px;
    overflow-y: auto;
    margin-bottom: 14px;
  }}
  .msg {{
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 12px;
    max-width: 92%;
  }}
  .bot {{
    background: #101d34;
    border: 1px solid #20365e;
    border-right: 4px solid var(--cyan);
    margin-right: auto;
  }}
  .user {{
    background: #0f3025;
    border: 1px solid #1c5742;
    border-right: 4px solid var(--green-hi);
    margin-left: auto;
  }}
  .msg-head {{
    font-size: 14px;
    font-weight: bold;
    color: var(--green-hi);
    margin-bottom: 5px;
  }}
  .bot .msg-head {{
    color: var(--cyan);
  }}
  .msg-body {{
    font-size: 18px;
  }}
  .form-row {{
    display: flex;
    gap: 10px;
  }}
  input[type="text"] {{
    flex: 1;
    background: #09101e;
    border: 1px solid #2a4470;
    color: var(--text);
    border-radius: 12px;
    padding: 13px 16px;
    font-size: 18px;
  }}
  input[type="text"]:focus {{
    outline: none;
    border-color: var(--green-hi);
  }}
  button.send-btn {{
    background: var(--green);
    color: #032218;
    border: none;
    border-radius: 12px;
    padding: 13px 24px;
    font-size: 18px;
    font-weight: bold;
    cursor: pointer;
  }}
  button.send-btn:hover {{
    background: var(--green-hi);
  }}
  .footer {{
    margin-top: 16px;
    text-align: center;
    color: var(--muted);
    font-size: 15px;
  }}
</style>
</head>
<body>
  <div class="app">
    <div class="header">
      <div>
        <h1 class="title">المساعد LOD</h1>
        <div class="subtitle">اختر المسار المناسب لك: أمن سيبراني أو أسئلة عامة وسوالف شاملة</div>
      </div>
      <div class="active-mode-badge" id="modeBadge">الوضع الحالي: {mode_label}</div>
    </div>

    <div class="mode-switcher">
      <button type="button" class="mode-card {cyber_active}" id="btnCyber" onclick="setMode('cyber')">
        <div class="mode-name">1) خيار الأمن السيبراني</div>
        <div class="mode-desc">فحص الرسائل والروابط والإيميلات، وشرح التصيد والتشفير والحماية.</div>
      </button>
      <button type="button" class="mode-card {general_active}" id="btnGeneral" onclick="setMode('general')">
        <div class="mode-name">2) خيار عام وشامل</div>
        <div class="mode-desc">أسئلة عامة وعشوائية، تاريخ المملكة، رياضيات، وسوالف طبيعية عن كل شيء.</div>
      </button>
    </div>

    <div class="copyright">
      <strong>حقوق النشر:</strong> {COPYRIGHT_NOTICE}
    </div>

    <div class="chips" id="quickChips"></div>

    <div class="chat-box" id="chatBox">
      {messages_html}
    </div>

    <form class="form-row" id="chatForm">
      <input type="text" id="promptInput" name="prompt" placeholder="اكتب سؤالك أو رسالتك هنا..." required autocomplete="off" />
      <button type="submit" class="send-btn">إرسال</button>
    </form>

    <div class="footer">{COPYRIGHT_NOTICE}</div>
  </div>

<script>
  let currentMode = "{CURRENT_MODE}";
  const chatBox = document.getElementById("chatBox");
  const chatForm = document.getElementById("chatForm");
  const promptInput = document.getElementById("promptInput");
  const quickChips = document.getElementById("quickChips");

  function renderChips() {{
    quickChips.innerHTML = "";
    const items = currentMode === "cyber"
      ? [
          ["فحص رسالة مشبوهة", "فحص: عاجل تم إيقاف حسابك البنكي تحقق من حسابك عبر http://bit.ly/check"],
          ["ما هو التصيد؟", "ما هو التصيد الاحتيالي؟"],
          ["التحقق بخطوتين", "ما هو التحقق بخطوتين؟"],
          ["نصائح كلمة مرور", "كيف أختار كلمة مرور قوية؟"],
          ["مسح المحادثة", "مسح"]
        ]
      : [
          ["متى تأسست المملكة؟", "متى تأسست المملكة العربية السعودية؟"],
          ["سولف معي", "سولف معي"],
          ["معلومة عشوائية", "أعطني معلومة عشوائية"],
          ["حل معادلة", "2x + 6 = 16"],
          ["مسح المحادثة", "مسح"]
        ];

    items.forEach(([label, cmd]) => {{
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.textContent = label;
      btn.onclick = () => sendPrompt(cmd);
      quickChips.appendChild(btn);
    }});
  }}

  function syncModeUI(mode) {{
    currentMode = mode;
    document.getElementById("btnCyber").classList.toggle("active", mode === "cyber");
    document.getElementById("btnGeneral").classList.toggle("active", mode === "general");
    document.getElementById("modeBadge").textContent = "الوضع الحالي: " + (mode === "cyber" ? "وضع الأمن السيبراني" : "وضع عام وشامل");
    promptInput.placeholder = mode === "cyber"
      ? "اكتب (فحص: النص) أو اسأل عن التصيد والحماية..."
      : "اسأل عن أي شيء (مثلاً: متى تأسست المملكة العربية السعودية؟) أو سولف معي...";
    renderChips();
  }}

  async function setMode(mode) {{
    const res = await fetch("/api/mode", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ mode }})
    }});
    const data = await res.json();
    syncModeUI(data.mode || mode);
    if (data.notice) {{
      addMessage("المساعد LOD", data.notice);
    }}
  }}

  function scrollBottom() {{
    chatBox.scrollTop = chatBox.scrollHeight;
  }}

  function escapeHtml(str) {{
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/\\n/g, "<br>");
  }}

  function addMessage(sender, text) {{
    const isUser = sender === "أنت";
    const box = document.createElement("div");
    box.className = "msg " + (isUser ? "user" : "bot");
    box.innerHTML = '<div class="msg-head">' + escapeHtml(sender) + '</div><div class="msg-body">' + escapeHtml(text) + '</div>';
    chatBox.appendChild(box);
    scrollBottom();
  }}

  async function sendPrompt(raw) {{
    const clean = raw.trim();
    if (!clean) return;

    if (clean === "مسح" || clean === "تنظيف" || clean === "clear") {{
      await fetch("/api/chat", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ prompt: clean }})
      }});
      window.location.reload();
      return;
    }}

    addMessage("أنت", clean);
    promptInput.value = "";
    promptInput.focus();

    const res = await fetch("/api/chat", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ prompt: clean }})
    }});
    const data = await res.json();
    if (data.reply) {{
      addMessage("المساعد LOD", data.reply);
    }}
  }}

  chatForm.addEventListener("submit", (e) => {{
    e.preventDefault();
    sendPrompt(promptInput.value);
  }});

  renderChips();
  scrollBottom();
  promptInput.focus();
</script>
</body>
</html>"""


class LODHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = render_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        global CURRENT_MODE
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8", errors="replace")

        if self.path == "/api/mode":
            try:
                payload = json.loads(body)
                m = payload.get("mode")
                if m in ("cyber", "general"):
                    CURRENT_MODE = m
            except Exception:
                pass
            notice = (
                "تم التبديل إلى (خيار الأمن السيبراني) — يمكنك فحص الرسائل والروابط أو السؤال عن مفاهيم الحماية."
                if CURRENT_MODE == "cyber"
                else "تم التبديل إلى (خيار عام وشامل) — اسأل عن أي معلومة عامة أو عشوائية أو سولف معي."
            )
            out = json.dumps({"mode": CURRENT_MODE, "notice": notice}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)
            return

        if self.path == "/api/chat":
            try:
                payload = json.loads(body)
                prompt = str(payload.get("prompt", "")).strip()
            except Exception:
                prompt = ""

            reply = None
            if prompt:
                if prompt not in ("مسح", "تنظيف", "clear"):
                    CHAT_LOG.append(("أنت", prompt))
                reply = generate_reply(prompt)
                if reply:
                    CHAT_LOG.append(("المساعد LOD", reply))

            out = json.dumps({"reply": reply, "mode": CURRENT_MODE}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)
            return

        params = urllib.parse.parse_qs(body)
        prompt = params.get("prompt", [""])[0].strip()
        if prompt:
            if prompt not in ("مسح", "تنظيف", "clear"):
                CHAT_LOG.append(("أنت", prompt))
            reply = generate_reply(prompt)
            if reply:
                CHAT_LOG.append(("المساعد LOD", reply))

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8501))
    server = HTTPServer(("0.0.0.0", port), LODHandler)
    print(f"المساعد LOD يعمل الآن على المنفذ: {port}")
    print(COPYRIGHT_NOTICE)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        
