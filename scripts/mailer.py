"""Mailer job for NL Oefenbank (runs in GitHub Actions, see .github/workflows/mailer.yml).

The workflow runs this every hour (--mode hourly). Each run:
  1. "hesabın onaylandı" mail to newly approved accounts + queued announcements
  2. the news mail, when the admin schedule says so (default: Monday 08:00, Amsterdam time);
     logged in nieuws_sent/{date}
  3. "Haftanın Hollandacası" for adults (an idiom, a word, a culture note, what is new on the site, and the week's
     word study from data/woordstudie.json), when the schedule says so (default: Thursday 19:00); content in
     data/weekbrief.json, logged in mail_log/brief-{date}
  Only for people who switch them on in their profile (off by default since Dec 2026):
  4. the weekly summary (default: Sunday 18:00); logged in mail_log/weekly-{date}
  5. the daily reminder (default: every day 16:00); logged in mail_log/daily-{date}
  Parents, on by default (profile: email_kitap):
  6. the Turkish books results of their child (default: every day 20:00), only on days the child finished
     something there, so at most one mail a day; logged in mail_log/kitap-{date}
  For the admins: the weekly wish summary (Monday 09:00) and, in August, children move up one groep.
Since Dec 2026 there is no separate word study mail and no daily Lezen mail any more (git history has them).
The schedule lives in Firestore settings/mail and is edited on the admin page.
Manual runs can force one job: --mode news, --mode brief, --mode weekly, --mode daily or --mode kitap (ignores the schedule).
--mode test sends a preview of the next news mail, a sample weekly summary and a sample welcome mail to one
address (TEST_TO, default: the sending address). It writes nothing, so the real schedule is not affected.

Secrets (GitHub > Settings > Secrets and variables > Actions)
  FIREBASE_SERVICE_ACCOUNT : JSON key of a Firebase service account (reads/writes Firestore)
  GMAIL_USER               : sending address, e.g. nloefenbank@gmail.com
  GMAIL_APP_PASSWORD       : Gmail app password of that address

--dry-run prints the mails instead of sending them and writes nothing to Firestore.
All mails go out as plain text + an HTML version in the site's colours.
"""
import argparse
import sys
import datetime as dt
import html
import json
import os
import re
import hashlib
import smtplib
import urllib.parse

from collections import Counter
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://zokcuoglu.github.io/nl-oefenbank/"
ROOT = Path(__file__).resolve().parent.parent
AMS = ZoneInfo("Europe/Amsterdam")
NOTE_WEEKLY = "Haftalık özeti profilinde sen açtın; istemiyorsan Profil sayfasından kapatabilirsin."
NOTE_ACCOUNT = "Hangi e-postaları alacağını sitede Profil sayfasından seçebilirsin."
NOTE_NEWS_MAIL = "Haftalık haberi istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_NEWS = "Bu duyuru NL Oefenbank üyelerine gönderildi."
NOTE_TALEP = "Bu özet sadece adminlere gider. Zamanını yönetim panelinin E-posta sekmesinden değiştirebilirsin."
NOTE_BRIEF = "“Haftanın Hollandacası”nı istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_KITAP = "Bu e-posta sadece çocuğun kitap sorusu çözdüğü gün gelir. İstemiyorsan Profil sayfasından kapatabilirsin."
NOTE_DAILY = "Günlük hatırlatmayı profilinde sen açtın; istemiyorsan Profil sayfasından kapatabilirsin."

# Site colours (light theme) for the HTML template; inline styles because mail clients drop <style>
C = {"ground": "#F2F4F7", "surface": "#FFFFFF", "line": "#D3DAE3", "ink": "#142033", "muted": "#566377",
     "accent": "#C8551B", "blue": "#1F4E8C", "blue_soft": "#DCE6F4",
     "a0": "#0E7C7B", "a1": "#2E7D4F", "a2": "#1F6FB0", "b1": "#B07A10", "b2": "#B8462F", "c1": "#7A3E9D"}
FONT = "'Segoe UI',Arial,Helvetica,sans-serif"


# ---------- helpers ----------

def module_titles():
    """Exercise id -> readable title, from the same catalog the website uses."""
    cat = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    titles = {m["id"]: m["title"] for m in cat["modules"]}
    titles.setdefault("nieuws", "Nieuws in niveaus (quiz)")
    titles.setdefault("tekrar", "Bugünkü tekrar")
    return titles


def is_approved(u):
    return u.get("role") == "admin" or u.get("status") == "approved"


def first_name(u):
    return (u.get("name") or "").split(" ")[0] or "Merhaba"


def iso(t):
    return t.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def esc(t):
    return html.escape(str(t or ""), quote=True)


def rich(t):
    """Escape, but keep <strong> from our own content files."""
    return re.sub(r"&lt;(/?)strong&gt;", r"<\1strong>", esc(t))


def text_to_html(text):
    """Plain text (paragraphs separated by blank lines) -> simple HTML, links made clickable."""
    out = []
    for p in re.split(r"\n\s*\n", (text or "").strip()):
        p = esc(p).replace("\n", "<br>")
        p = re.sub(r"(https?://[^\s<]+)", r'<a href="\1" style="color:%s">\1</a>' % C["blue"], p)
        out.append(f'<p style="margin:0 0 14px;line-height:1.6">{p}</p>')
    return "".join(out)


def html_wrap(title, inner, note=""):
    """Branded e-mail layout: header bar, white card, footer with site link."""
    return f"""<!doctype html><html><body style="margin:0;padding:0;background:{C['ground']}">
<div style="max-width:640px;margin:0 auto;padding:24px 16px;font-family:{FONT};color:{C['ink']};font-size:16px">
  <div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:{C['muted']}">Hollandaca çalışma</div>
  <div style="font-size:22px;font-weight:700;margin:2px 0 16px">NL Oefenbank</div>
  <div style="background:{C['surface']};border:1px solid {C['line']};border-radius:12px;padding:24px">
    <h1 style="font-size:21px;margin:0 0 16px;line-height:1.3">{esc(title)}</h1>
    {inner}
  </div>
  <p style="font-size:13px;color:{C['muted']};margin:16px 4px 0;line-height:1.5">
    <a href="{SITE}" style="color:{C['accent']};font-weight:600">NL Oefenbank'a git</a><br>{esc(note)}<br><a href="{SITE}profile.html" style="color:{C['muted']};text-decoration:underline">E-posta ayarları / abonelikten çık</a></p>
</div></body></html>"""


def button(url, label):
    return (f'<p style="margin:18px 0"><a href="{esc(url)}" style="background:{C["accent"]};color:#fff;text-decoration:none;'
            f'padding:11px 20px;border-radius:8px;font-weight:600;display:inline-block">{esc(label)}</a></p>')


# ---------- mail sending ----------

class GmailSender:
    """Sends text + HTML mail through Gmail SMTP with an app password."""

    def __init__(self, user, password):
        self.user, self.password = user, password
        self.smtp = None

    def _conn(self):
        # Log in once and reuse the connection: sending one mail per person means many mails per run
        if self.smtp is None:
            self.smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            self.smtp.login(self.user, self.password)
        return self.smtp

    def send(self, to, subject, body, bcc=None, html_body=None):
        msg = EmailMessage()
        msg["From"] = f"NL Oefenbank <{self.user}>"
        msg["To"] = to
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain="nloefenbank")
        # Gmail shows an "Unsubscribe" link for this; it leads to the profile page where mails can be turned off
        msg["List-Unsubscribe"] = f"<{SITE}profile.html>, <mailto:{self.user}?subject=unsubscribe>"
        msg.set_content(body)
        if html_body:
            msg.add_alternative(html_body, subtype="html")
        self._conn().send_message(msg, to_addrs=[to] + list(bcc or []))


class PrintSender:
    """Dry run: show what would be sent (text part only, HTML length)."""

    def __init__(self):
        self.sent = []

    def send(self, to, subject, body, bcc=None, html_body=None):
        self.sent.append({"to": to, "subject": subject, "body": body, "bcc": list(bcc or []), "html": html_body or ""})
        print(f"--- MAIL to={to} bcc={len(bcc or [])} subject={subject!r} html={len(html_body or '')} chars\n{body}\n")


class LoggingSender:
    """Wraps the real sender and remembers every mail of this run, so the admin panel can show who got which mail
    (collection mail_sent, written by save_sent at the end of the run). `job` is set before each kind of mail."""

    def __init__(self, inner):
        self.inner, self.job, self.log = inner, "hourly", []

    def __getattr__(self, name):            # user, smtp … of the real sender
        return getattr(self.inner, name)

    def send(self, to, subject, body, bcc=None, html_body=None):
        self.inner.send(to, subject, body, bcc=bcc, html_body=html_body)
        self.log.append({"job": self.job, "to": [to] + list(bcc or []), "subject": subject, "body": body})


def save_sent(db, sender, now):
    """One document per kind of mail and subject in this run: recipients (name + address), count and the text of the
    first mail (personal summaries differ per person, so this is one example). Mails to admins are listed too."""
    log = getattr(sender, "log", [])
    if not log:
        return
    names = {}
    for d in db.collection("users").stream():
        u = d.to_dict()
        if u.get("email"):
            names[u["email"].lower()] = u.get("name", "")
    groups = {}
    for m in log:
        groups.setdefault((m["job"], m["subject"]), []).append(m)
    for (job, subject), mails in groups.items():
        to = sorted({a for m in mails for a in m["to"]})
        key = hashlib.sha1(f"{job}|{subject}".encode()).hexdigest()[:8]
        db.collection("mail_sent").document(f"{now.astimezone(AMS):%Y%m%d%H}-{job}-{key}").set({
            "job": job, "subject": subject, "date": now.astimezone(AMS).date().isoformat(), "sent_at": iso(now),
            "count": len(to), "to": [{"email": a, "name": names.get(a.lower(), "")} for a in to],
            "body": mails[0]["body"][:20000]})
    print(f"mail_sent: {len(groups)} entries, {len(log)} mails")


def sender_address(sender):
    return getattr(sender, "user", None) or os.environ.get("GMAIL_USER", "nloefenbank@gmail.com")


def send_simple(sender, to, subject, title, text, note, bcc=None, link=None, link_label=None):
    """One helper for welcome/weekly/announcement mails: same text in plain and HTML form."""
    inner = text_to_html(text) + (button(link, link_label) if link else "")
    plain = text + (f"\n\n{link_label}: {link}" if link else "") + f"\n\n--\nNL Oefenbank · {SITE}\n{note}\nAbonelikten çık: {SITE}profile.html"
    sender.send(to, subject, plain, bcc=bcc, html_body=html_wrap(title, inner, note))


# ---------- hourly: welcome + announcements ----------

def run_hourly(db, sender, now, dry_run=False):
    users = [(d.id, d.to_dict()) for d in db.collection("users").stream()]

    for uid, u in users:
        if is_approved(u) and u.get("email") and not u.get("welcome_sent_at"):
            text = (f"Merhaba {first_name(u)},\n\nNL Oefenbank hesabın onaylandı. Artık siteye girip alıştırmalara başlayabilirsin.\n\n"
                    "Her pazartesi bir haber, her perşembe “Haftanın Hollandacası” e-postası alacaksın. Diğer e-postaları Profil sayfasından açabilirsin.")
            send_simple(sender, u["email"], "NL Oefenbank: hesabın onaylandı", "Hesabın onaylandı", text, NOTE_ACCOUNT,
                        link=SITE, link_label="Siteye git")
            if not dry_run:
                db.collection("users").document(uid).update({"welcome_sent_at": iso(now)})

    approved = [u for _, u in users if is_approved(u) and u.get("email")]
    by_email = {u["email"]: u for u in approved}
    for a in db.collection("announcements").stream():
        n = a.to_dict()
        if n.get("sent_at"):
            continue
        # Audience: all (default), adult or child accounts; children's parents follow their child's audience
        aud = n.get("audience") or "all"
        rec = sorted({u["email"] for u in approved if aud == "all" or u.get("type") == aud or (aud == "adult" and u.get("role") == "admin")})
        if not rec:
            continue
        # One mail per person, addressed to them (a To: own-address + BCC mail looks like bulk mail / spam)
        for email in rec:
            send_simple(sender, email, f"NL Oefenbank: {n.get('subject', '')}", n.get("subject", ""),
                        f"Merhaba {first_name(by_email[email])},\n\n{n.get('body', '')}", NOTE_NEWS)
        if not dry_run:
            db.collection("announcements").document(a.id).update({"sent_at": iso(now), "recipients": len(rec)})


# ---------- schedule (settings/mail, edited on the admin page) ----------

# weekday: 1 = Monday ... 7 = Sunday (ISO), hour: 0-23 Amsterdam time
DEFAULT_SCHEDULE = {"news": {"enabled": True, "weekday": 1, "hour": 8},
                    "weekly": {"enabled": True, "weekday": 7, "hour": 18},
                    "brief": {"enabled": True, "weekday": 4, "hour": 19},
                    "talep": {"enabled": True, "weekday": 1, "hour": 9},
                    # weekday 0 = every day
                    "daily": {"enabled": True, "weekday": 0, "hour": 16},
                    "kitap": {"enabled": True, "weekday": 0, "hour": 20}}


def load_schedule(db):
    """Admin settings merged over the defaults, so a missing or half-filled doc still works."""
    snap = db.collection("settings").document("mail").get()
    saved = (snap.to_dict() or {}) if snap.exists else {}
    out = {}
    for job, d in DEFAULT_SCHEDULE.items():
        out[job] = {**d, **{k: v for k, v in (saved.get(job) or {}).items() if k in d}}
    return out


CATCH_UP = dt.timedelta(hours=48)


def last_slot(job_cfg, now):
    """Most recent scheduled moment (chosen weekday and hour, Amsterdam time) that is not in the future."""
    local = now.astimezone(AMS)
    if int(job_cfg["weekday"]) == 0:   # every day: today's hour, or yesterday's if it has not come yet
        slot = local.replace(hour=int(job_cfg["hour"]), minute=0, second=0, microsecond=0)
        return slot - dt.timedelta(days=1) if slot > local else slot
    days_back = (local.isoweekday() - int(job_cfg["weekday"])) % 7
    slot = (local - dt.timedelta(days=days_back)).replace(hour=int(job_cfg["hour"]), minute=0, second=0, microsecond=0)
    return slot - dt.timedelta(days=7) if slot > local else slot


def is_due(job_cfg, now, sent_dates):
    """Due when the last scheduled moment has passed, nothing was sent since then, and it was at most 48 hours ago.
    GitHub's hourly schedule sometimes skips hours, so a later run still catches up; the 48-hour limit stops an
    old, missed slot (e.g. right after changing the schedule) from sending at an odd moment."""
    if not job_cfg.get("enabled"):
        return False
    slot = last_slot(job_cfg, now)
    return now - slot <= CATCH_UP and not any(d >= slot.date().isoformat() for d in sent_dates)


# ---------- news item ----------

def load_news():
    return json.loads((ROOT / "data" / "nieuws.json").read_text(encoding="utf-8"))["items"]


def toets_for(item):
    """The mixed test that opens together with this item (tests cover 1-3, 1-4, ...), or None."""
    data = json.loads((ROOT / "data" / "nieuws.json").read_text(encoding="utf-8"))
    return next((t for t in data.get("toetsen", []) if t.get("tot") == item.get("nr")), None)


def pick_news(items, sent_log):
    """Next item: the first one never sent (file order); after a full round, the one sent longest ago."""
    last = {}
    for s in sent_log:
        last[s["item_id"]] = max(last.get(s["item_id"], ""), s.get("date", ""))
    fresh = [i for i in items if i["id"] not in last]
    if fresh:
        return fresh[0]
    return min(items, key=lambda i: last.get(i["id"], ""))


def pipe_rows(raw, n):
    rows = []
    for line in (raw or "").split("\n"):
        if line.strip():
            c = [x.strip() for x in line.split("|")]
            rows.append(c + [""] * (n - len(c)))
    return rows


def news_html(item, date_str, greeting=""):
    """News mail: video, the story at A1-C1, idioms, words, grammar; the quiz is on the site."""
    url = f"{SITE}nieuws/?id={item['id']}"
    video = ""
    if item.get("video_url"):
        sep = "&" if "?" in item["video_url"] else "?"
        vurl = item["video_url"] + (f"{sep}t={item['video_start']}s" if item.get("video_start") else "")
        thumb = f'<a href="{esc(vurl)}"><img src="{esc(item.get("afbeelding_url", ""))}" alt="video" style="width:100%;border-radius:8px;display:block"></a>' if item.get("afbeelding_url") else ""
        part = ""
        if item.get("video_end"):
            mm = lambda x: f"{x // 60}:{x % 60:02d}"
            part = f'<p style="color:{C["muted"]};font-size:14px;margin:0 0 8px">Bu haber videonun {mm(item.get("video_start", 0))}–{mm(item["video_end"])} arasındaki kısmı.</p>'
        video = thumb + button(vurl, f"▶ Videoyu izle ({item.get('bron') or 'YouTube'})") + part

    def levelbox(l):
        paras = "".join(f'<p style="margin:0 0 10px;line-height:1.65">{rich(p).replace(chr(10), "<br>")}</p>' for p in re.split(r"\n\s*\n", item.get(l) or "") if p.strip())
        gloss = f'<div style="font-size:13px;color:{C["muted"]};border-top:1px dashed {C["line"]};padding-top:6px;margin-top:6px">{rich(item["gloss"][l])}</div>' if (item.get("gloss") or {}).get(l) else ""
        return (f'<div style="border-left:4px solid {C[l]};padding:2px 0 2px 14px;margin:16px 0">'
                f'<div style="font-weight:700;color:{C[l]};font-size:13px;margin-bottom:6px">{l.upper()}</div>{paras}{gloss}</div>')

    idioms = ""
    if item.get("uitdrukkingen"):
        rows = "".join(f'<p style="margin:0 0 12px"><b>{esc(u.get("nl"))}</b>'
                       + (f' <span style="font-size:12px;font-weight:700;color:{C.get(str(u.get("niveau", "")).lower(), C["muted"])}">{esc(u.get("niveau"))}</span>' if u.get("niveau") else "")
                       + f' — {esc(u.get("tr"))}<br>'
                       f'<span style="color:{C["muted"]};font-size:14px">{esc(u.get("uitleg", ""))}</span>'
                       + (f'<br><i style="font-size:14px">{esc(u.get("voorbeeld"))}</i>' if u.get("voorbeeld") else "") + "</p>"
                       for u in item["uitdrukkingen"])
        idioms = f'<h2 style="font-size:17px;margin:24px 0 8px">Günlük deyimler</h2>{rows}'

    vocab = ""
    vr = pipe_rows(item.get("woordenschat"), 6)  # woord | soort | betekenis | voorbeeld | turks | niveau
    if vr:
        td = f'style="border-bottom:1px solid {C["line"]};padding:6px 8px;vertical-align:top;font-size:14px"'
        vocab = (f'<h2 style="font-size:17px;margin:24px 0 8px">Woordenschat</h2><table style="border-collapse:collapse;width:100%">'
                 + "".join(f"<tr><td {td}><b>{esc(c[0])}</b></td><td {td}>{esc(c[2])}</td><td {td}><b>{esc(c[4])}</b></td></tr>" for c in vr) + "</table>")

    grammar = ""
    if item.get("grammatica"):
        g = []
        for t in item["grammatica"].split("\n"):
            t = t.strip()
            if not t:
                continue
            if re.match(r"^\d+\)", t):
                g.append(f'<p style="font-weight:700;color:{C["blue"]};margin:14px 0 6px">{esc(t)}</p>')
            elif t.startswith("•"):
                g.append(f'<div style="background:{C["blue_soft"]};border-radius:6px;padding:6px 10px;margin:4px 0;font-size:14px">{esc(t[1:].strip())}</div>')
            else:
                g.append(f'<p style="margin:4px 0">{esc(t)}</p>')
        grammar = f'<h2 style="font-size:17px;margin:24px 0 8px">Grammatica</h2>{"".join(g)}'

    n_q = len(item.get("toets") or [])
    quiz = (f'<h2 style="font-size:17px;margin:24px 0 8px">Quiz</h2>'
            f'<p style="line-height:1.6">Sitede {n_q} soruluk bir quiz seni bekliyor: içerik, kelimeler, deyimler ve gramer. '
            f'Sonuçların kaydedilir; her 3 haberden sonra karma bir sınav açılır.</p>') if n_q else ""

    nr = f"#{item['nr']} " if item.get("nr") else ""
    toets = toets_for(item)
    if toets:
        turl = f"{SITE}nieuws/?toets={toets['id']}"
        quiz += (f'<div style="border:2px dashed {C["line"]};border-radius:10px;padding:12px 14px;margin:16px 0">'
                 f'<b>Yeni karma sınav açıldı: {esc(toets["titel"])}</b><br>'
                 f'<span style="color:{C["muted"]};font-size:14px">20 soru; bu ana kadarki bütün haberlerden.</span>'
                 + button(turl, "Sınava başla") + '</div>')
    inner = ((f'<p style="line-height:1.6">{esc(greeting)}</p>' if greeting else "")
             + f'<p style="color:{C["muted"]};margin:-8px 0 12px">{esc(date_str)} · {esc(item.get("bron", ""))} · video {esc(item.get("niveau_video", ""))} · metin A0 → C1</p>'
             + video + "".join(levelbox(l) for l in ["a0", "a1", "a2", "b1", "b2", "c1"]) + idioms + vocab + grammar + quiz
             + button(url, "Sitede aç: quiz"))
    plain = ((f"{greeting}\n\n" if greeting else "") + f"{nr}{item['titel']} ({date_str})\n\nVideo: {item.get('video_url', '')}\n\n"
             + "\n\n".join(f"[{l.upper()}]\n{re.sub(r'<[^>]+>', '', item.get(l) or '')}" for l in ["a0", "a1", "a2", "b1", "b2", "c1"])
             + f"\n\nQuiz: {url}"
             + (f"\nYeni karma sınav: {toets['titel']} – {SITE}nieuws/?toets={toets['id']}" if toets else "")
             + f"\n\n--\nNL Oefenbank · {SITE}\n{NOTE_NEWS_MAIL}\nAbonelikten çık: {SITE}profile.html")
    return plain, html_wrap(f"{nr}{item['titel']}", inner, NOTE_NEWS_MAIL)


def wants_news(u):
    """Profile checkbox (email_news), on unless switched off. (Before Oct 2026 the news switch was called
    email_daily; that name is now the daily reminder, so it no longer counts here.)"""
    return u.get("email_news") is not False


def run_news(db, sender, now, dry_run=False, force=False):
    today = now.astimezone(AMS).date().isoformat()
    log_col = db.collection("nieuws_sent")
    sent = [d.to_dict() for d in log_col.stream()]
    if not force and any(s.get("date") == today for s in sent):
        print(f"news: already sent for {today}")
        return
    items = load_news()
    todays = next((x for x in sent if x.get("date") == today), None)
    # Manual re-run on the same day: send today's item again, not the next one
    item = next((i for i in items if todays and i["id"] == todays.get("item_id")), None) or pick_news(items, sent)
    users = [d.to_dict() for d in db.collection("users").stream()]
    subs = {u["email"]: u for u in users if is_approved(u) and u.get("email") and u.get("type") != "child" and wants_news(u)}
    rec = sorted(subs)
    if not rec:
        print("news: no subscribers")
        return
    date_str = now.astimezone(AMS).strftime("%d-%m-%Y")
    # One mail per person, addressed to them and starting with their name
    for email in rec:
        plain, html_body = news_html(item, date_str, greeting=f"Merhaba {first_name(subs[email])},")
        sender.send(email, f"🇳🇱 Nieuws #{item.get('nr', '')}: {item['titel']}", plain, html_body=html_body)
    print(f"news: #{item.get('nr')} {item['titel']} -> {len(rec)} recipients")
    if not dry_run:
        log_col.document(today).set({"date": today, "item_id": item["id"], "titel": item["titel"], "sent_at": iso(now), "recipients": len(rec)})


# ---------- weekly summary ----------

# Rekenen & meetkunde and Natuur & techniek (kids/rekenen.html): one line per topic, so a parent sees where it
# goes well and where not. Each answer has qid "topic:level:kind"; level 1 = straight sum, 2 = the other way
# round, 3 = word problem. Topic names come from data/rekenen-konular.json (made by scripts/build_konular.mjs).
TOPIC_MODULES = {"g5-rekenen": "Rekenen & meetkunde", "g5-natuur": "Natuur & techniek"}
LEVEL_TR = {"1": "düz hesap", "2": "tersinden", "3": "problem"}


def topic_names():
    try:
        return json.loads((ROOT / "data" / "rekenen-konular.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def topic_lines(attempts):
    names = topic_names()
    out = []
    for mod, title in TOPIC_MODULES.items():
        per = {}   # topic id -> {"ok", "tot", "wrong": Counter(level)}
        for a in attempts:
            if a.get("module") != mod:
                continue
            for an in (a.get("answers") or []):
                parts = str(an.get("qid") or "").split(":")
                if len(parts) != 3:
                    continue
                t = per.setdefault(parts[0], {"ok": 0, "tot": 0, "wrong": Counter()})
                t["tot"] += 1
                if an.get("correct"):
                    t["ok"] += 1
                else:
                    t["wrong"][parts[1]] += 1
        if not per:
            continue
        out.append(f"\n{title}, konu konu:")
        # weakest topic first: that is where help is needed
        for tid, t in sorted(per.items(), key=lambda kv: kv[1]["ok"] / kv[1]["tot"]):
            name = names.get(tid, {}).get("tr") or tid
            line = f"  • {name}: {t['tot']} soru, %{round(100 * t['ok'] / t['tot'])} doğru"
            if t["wrong"]:
                line += " (yanlışlar: " + ", ".join(f"{LEVEL_TR.get(lv, lv)} {k}" for lv, k in sorted(t["wrong"].items())) + ")"
            out.append(line)
    return out


def weekly_text(u, attempts, titles, today):
    """Plain-text summary of the last 7 days for one account."""
    lines = []
    by_mod = {}
    for a in attempts:
        m = a.get("module") or "lezen"
        s = by_mod.setdefault(m, {"n": 0, "ok": 0, "tot": 0})
        s["n"] += 1
        s["ok"] += a.get("score", 0) or 0
        s["tot"] += a.get("total", 0) or 0
    if by_mod:
        n = sum(s["n"] for s in by_mod.values())
        lines.append(f"Bu hafta {n} tur çözüldü:")
        for m, s in sorted(by_mod.items(), key=lambda kv: -kv[1]["n"]):
            if s["tot"]:
                pct = round(100 * s["ok"] / s["tot"])
                lines.append(f"  • {titles.get(m, m)}: {s['n']} tur, %{pct} doğru")
            else:
                # Modules without an automatic score (Spreken: the AI scores it) show only the count
                lines.append(f"  • {titles.get(m, m)}: {s['n']} tur")
        # Multiplication tables (Slimspel): the sums that went wrong most often this week,
        # so a parent sees what to practise. qid is the sum itself, e.g. "7×8".
        wrong = Counter(an.get("qid") for a in attempts if a.get("module") == "slimspel-tafels"
                        for an in (a.get("answers") or []) if not an.get("correct") and an.get("qid"))
        if wrong:
            top = ", ".join(f"{q} ({k} kez)" for q, k in wrong.most_common(5))
            lines.append(f"\nTafels'te en çok yanlış yapılanlar: {top}")
        lines.extend(topic_lines(attempts))
    else:
        lines.append("Bu hafta hiç tur çözülmedi. Kısa bir Hızlı 10 bile fark yaratır.")

    exams = []
    for m, d in (u.get("exams") or {}).items():
        if not d:
            continue
        try:
            left = (dt.date.fromisoformat(d) - today).days
        except ValueError:
            continue
        if left >= 0:
            exams.append(f"  • {titles.get(m, m)}: {left} gün ({d})")
    if exams:
        lines.append("\nSınavlara kalan süre:")
        lines.extend(exams)
    return "\n".join(lines)


def wants_weekly(u):
    """Switched on in the profile (email_weekly; for a child the parent sets it); off by default since Dec 2026."""
    return u.get("email_weekly") is True


def run_weekly(db, sender, now, dry_run=False, force=False):
    titles = module_titles()
    today = now.astimezone(AMS).date()
    log_ref = db.collection("mail_log").document(f"weekly-{today.isoformat()}")
    if not force and log_ref.get().exists:
        print(f"weekly: already sent for {today}")
        return
    count = 0
    cutoff = iso(now - dt.timedelta(days=7))
    users = {d.id: d.to_dict() for d in db.collection("users").stream()}

    for uid, u in users.items():
        if not is_approved(u) or not u.get("email"):
            continue
        att = [d.to_dict() for d in where_gte(db.collection("users").document(uid).collection("attempts"), "finished_at", cutoff).stream()]
        summary = weekly_text(u, att, titles, today)
        name = u.get("name") or "Öğrenci"

        if wants_weekly(u):
            send_simple(sender, u["email"], "NL Oefenbank: haftalık özetin", "Haftalık özetin",
                        f"Merhaba {first_name(u)},\n\n{summary}", NOTE_WEEKLY, link=SITE, link_label="Çalışmaya devam et")
            count += 1

        # Children: the linked parent gets a copy (once, even if they share an e-mail address)
        parent = users.get(u.get("parent_uid") or "")
        if wants_weekly(u) and u.get("type") == "child" and parent and parent.get("email") and parent["email"] != u["email"]:
            send_simple(sender, parent["email"], f"NL Oefenbank: {name} için haftalık özet", f"{name} için haftalık özet",
                        f"Merhaba {first_name(parent)},\n\n{name} bu hafta:\n\n{summary}", NOTE_WEEKLY)
            count += 1

    if not dry_run:
        log_ref.set({"job": "weekly", "date": today.isoformat(), "sent_at": iso(now), "mails": count})


def where_gte(col, field, value):
    """Firestore 'field >= value' that works on old and new firebase-admin versions."""
    try:
        from google.cloud.firestore_v1.base_query import FieldFilter
        return col.where(filter=FieldFilter(field, ">=", value))
    except ImportError:
        return col.where(field, ">=", value)


# ---------- weekly brief: "Haftanın Hollandacası" (adults) ----------

def load_brief():
    return json.loads((ROOT / "data" / "weekbrief.json").read_text(encoding="utf-8"))


def pick_week(weeks, sent_ids, today):
    """The newest week whose date has come and that was not sent yet. Older unsent weeks are skipped for good:
    their culture notes belong to their own dates (no Sinterklaas in January). None when nothing is due."""
    current = max((w for w in weeks if w["datum"] <= today), key=lambda w: w["datum"], default=None)
    return current if current and current["id"] not in sent_ids else None


def wants_brief(u):
    """Adults, on by default; switched off on the profile page (email_brief)."""
    return u.get("type") != "child" and bool(u.get("email_brief", True))


def pick_tanitim(sent_ids):
    """Next game / kids section to introduce in the brief (data/oyunlar.json 'tanitim'): the first one not sent
    yet; when all were sent, start again at the top (only the sends after the last full round count)."""
    items = json.loads((ROOT / "data" / "oyunlar.json").read_text(encoding="utf-8"))["tanitim"]
    ids = [t["id"] for t in items]
    rounds = Counter(x for x in sent_ids if x in ids)
    done = min(rounds[i] for i in ids) if ids else 0
    return next((t for t in items if rounds[t["id"]] <= done), None)


_POOL = None
def word_entry(ref):
    """A word or idiom of the mail, read from the word pool (data/woorden.json, built from scripts/content/
    woorden.csv + uitdrukkingen.csv), so the mail shows the same meaning as the site. ref = {"id": ..., and
    optionally this mail's own voorbeeld / voorbeeld_tr}. Adds "href": the word page of this word."""
    global _POOL
    if _POOL is None:
        data = json.loads((ROOT / "data" / "woorden.json").read_text(encoding="utf-8"))
        _POOL = ({w["id"]: w for w in data["woorden"]}, data.get("alias", {}))
    by_id, alias = _POOL
    rid = alias.get(ref["id"], ref["id"])
    if rid not in by_id:
        raise SystemExit(f"weekbrief: word id {ref['id']} is not in the word pool")
    w = dict(by_id[rid])
    w.update({k: v for k, v in ref.items() if k != "id"})
    # same key as kelime/index.html: lower case, no article
    key = re.sub(r"^(de|het|een)\s+", "", w["nl"].strip().lower())
    w["href"] = "kelime/?w=" + urllib.parse.quote(key)
    return w


def woord_sent_ids(db):
    """Word study entries already mailed: in the Thursday briefs ("woord_ids") or in the old Tuesday mails."""
    logs = [d.to_dict() for d in db.collection("mail_log").stream()]
    return ({i for x in logs if x.get("job") == "brief" for i in x.get("woord_ids", [])}
            | {x.get("woord_id") for x in logs if x.get("job") == "woord"} | {i for x in logs if x.get("job") == "woord" for i in x.get("extra_ids", [])})


WOORD_KIND = {"woord": ("Kelime", "woordstudie/?w="), "kalip": ("Günlük konuşma", "woordstudie/?bolum=gunluk&w="), "deyim": ("Deyim", "woordstudie/?w=")}


def woord_part(entries):
    """The brief's word study part: one line per entry (word, daily-speech pattern, idiom) with a link.
    Returns (plain lines, html)."""
    if not entries:
        return [], ""
    rows = []
    for x in entries:
        label, path = WOORD_KIND[soort(x)]
        head = f"{x.get('lidwoord', '')} {x['woord']}".strip()
        rows.append((label, head, x["tr"], x.get("kort", ""), SITE + path + x["id"]))
    plain = ["KELİME İNCELEMESİ (sitede salı yayınlandı)"] + [f"  • {l}: {h}  –  {t}\n    {k}\n    {u}" for l, h, t, k, u in rows] + [""]
    html = "".join(f'<div style="margin:8px 0;line-height:1.5"><span style="font-size:12px;color:{C["muted"]}">{esc(l)}</span><br>'
                   f'<a href="{esc(u)}" style="color:inherit;font-weight:700;text-decoration:underline" lang="nl">{esc(h)}</a>'
                   f' <span style="color:{C["muted"]}">{esc(t)}</span>' + (f'<br><span style="font-size:14px">{esc(k)}</span>' if k else "") + "</div>"
                   for l, h, t, k, u in rows)
    return plain, html


def brief_mail(week, nieuw, greeting, tanitim=None, woorden=()):
    """Plain text and HTML of one brief. nieuw = list of {tekst, href} to show under "Sitede yeni";
    tanitim = one game or kids section to introduce this week; woorden = the week's word study entries."""
    d, w, c, pr = word_entry(week["deyim"]), word_entry(week["woord"]), week["cultuur"], week["probeer"]
    link = lambda href: SITE + (href or "")
    plain = [greeting, "",
             "HAFTANIN DEYİMİ", f"{d['nl']}  –  {d['tr']}"] + ([d["uitleg"]] if d["uitleg"] else []) + [
             f"Örnek: {d['voorbeeld']}", f"({d['voorbeeld_tr']})", link(d["href"]), "",
             f"HAFTANIN KELİMESİ ({w['niveau']})", f"{w['nl']}  –  {w['tr']}", f"Örnek: {w['voorbeeld']}", f"({w['voorbeeld_tr']})", link(w["href"]), "",
             f"HOLLANDA'DA: {c['titel']}", c["tekst"], ""]
    wp_plain, wp_html = woord_part(woorden)
    plain += wp_plain
    if nieuw:
        plain += ["SİTEDE YENİ"] + [f"  • {n['tekst']}" + (f" {link(n['href'])}" if n.get("href") else "") for n in nieuw] + [""]
    if tanitim:
        plain += ["BU HAFTA TANIYALIM: " + tanitim["titel"], tanitim["tekst"], link(tanitim["href"]), ""]
    plain += ["BU HAFTA BUNU DENE", pr["tekst"], link(pr["href"])]

    label = lambda t: f'<div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:{C["muted"]};margin:22px 0 6px">{esc(t)}</div>'
    # The word itself links to its word page (all meanings, examples, where it is used on the site)
    big = lambda nl, tr, href: (f'<div style="font-size:19px;font-weight:700;line-height:1.35" lang="nl">'
                                f'<a href="{esc(link(href))}" style="color:inherit;text-decoration:underline">{esc(nl)}</a></div>'
                                f'<div style="color:{C["muted"]};margin:2px 0 8px">{esc(tr)}</div>')
    example = lambda nl, tr: (f'<div style="border-left:3px solid {C["accent"]};padding:4px 0 4px 12px;margin:8px 0 0">'
                              f'<span lang="nl" style="font-style:italic">{esc(nl)}</span><br><span style="color:{C["muted"]};font-size:14px">{esc(tr)}</span></div>')
    inner = (f'<p style="margin:0 0 4px">{esc(greeting)}</p>'
             + label("Haftanın deyimi") + big(d["nl"], d["tr"], d["href"]) + (f'<div style="line-height:1.55">{esc(d["uitleg"])}</div>' if d["uitleg"] else "") + example(d["voorbeeld"], d["voorbeeld_tr"])
             + label(f"Haftanın kelimesi · {w['niveau']}") + big(w["nl"], w["tr"], w["href"]) + example(w["voorbeeld"], w["voorbeeld_tr"])
             + label("Hollanda'da") + f'<div style="font-weight:700;margin-bottom:4px">{esc(c["titel"])}</div><div style="line-height:1.6">{esc(c["tekst"])}</div>')
    if wp_html:
        inner += label("Kelime incelemesi · sitede salı yayınlandı") + wp_html
    if nieuw:
        inner += label("Sitede yeni") + "".join(
            f'<div style="margin:4px 0;line-height:1.5">• ' + (f'<a href="{esc(link(n["href"]))}" style="color:{C["blue"]}">{esc(n["tekst"])}</a>' if n.get("href") else esc(n["tekst"])) + "</div>"
            for n in nieuw)
    if tanitim:
        inner += (label("Bu hafta tanıyalım") + f'<div style="font-weight:700;margin-bottom:4px">{esc(tanitim["titel"])}</div>'
                  + f'<div style="line-height:1.6">{esc(tanitim["tekst"])}</div>'
                  + f'<div style="margin-top:6px"><a href="{esc(link(tanitim["href"]))}" style="color:{C["blue"]}">Aç →</a></div>')
    inner += label("Bu hafta bunu dene") + f'<div style="line-height:1.55">{esc(pr["tekst"])}</div>' + button(link(pr["href"]), "Hemen dene")
    return "\n".join(plain), inner


# ---------- weekly word study ("Kelime incelemesi"): published on the site on Tuesdays, mailed in the brief ----------

def load_woord():
    return json.loads((ROOT / "data" / "woordstudie.json").read_text(encoding="utf-8"))


def soort(w):
    """Kind of entry in woordstudie.json: "woord" (default), "kalip" (daily-speech pattern) or "deyim" (idiom)."""
    return w.get("soort", "woord")


def pick_woord(words, sent_ids, today, kind="woord"):
    """The oldest entry of this kind whose date has come and that was not mailed yet (a missed one is not skipped:
    they are not tied to a season). sent_ids: ids in the Thursday briefs and in the old Tuesday mails."""
    due = [w for w in words if soort(w) == kind and w["datum"] <= today and w["id"] not in sent_ids]
    return min(due, key=lambda w: w["datum"]) if due else None


NIEUW_MAX = 3   # "Sitede yeni" lines per brief; lines that do not fit move on to the next briefs


def nieuw_key(n):
    """Stable id of a "Sitede yeni" line (a typo fix later in the text keeps the key)."""
    return f"{n['datum']}|{n.get('href', '')}|{n['tekst'][:30]}"


def nieuw_queue(data, logs, now):
    """The "Sitede yeni" lines for the next brief: oldest first, not shown in an earlier brief, at most NIEUW_MAX.
    Briefs log the keys they showed ("nieuw_keys"). Older briefs did not: everything dated up to the last such
    brief counts as done. With no brief at all, only the last 14 days count."""
    today = now.astimezone(AMS).date().isoformat()
    briefs = [x for x in logs if x.get("week_id")]
    shown = {k for x in briefs for k in x.get("nieuw_keys", [])}
    start = max((x.get("date", "") for x in briefs if "nieuw_keys" not in x),
                default="" if briefs else (now.astimezone(AMS).date() - dt.timedelta(days=14)).isoformat())
    todo = [n for n in data.get("nieuw", []) if start < n["datum"] <= today and nieuw_key(n) not in shown]
    # Lines marked "eerst" (must be in the next mail) go first, then the oldest
    return sorted(todo, key=lambda n: (not n.get("eerst"), n["datum"]))[:NIEUW_MAX]


def run_brief(db, sender, now, dry_run=False, force=False):
    today = now.astimezone(AMS).date().isoformat()
    log_col = db.collection("mail_log")
    logs = [x for x in (d.to_dict() for d in log_col.stream()) if x.get("job") == "brief"]
    if not force and any(x.get("date") == today for x in logs):
        print(f"brief: already sent for {today}")
        return
    data = load_brief()
    sent = {x.get("week_id") for x in logs}
    week = pick_week(data["weken"], sent, today)
    users = [d.to_dict() for d in db.collection("users").stream()]
    if not week and any(w["datum"] > today and w["id"] not in sent for w in data["weken"]):
        # The next week's date has not come yet (e.g. the schedule day was moved): wait for it
        print("brief: next week is not due yet")
        return
    if not week:
        # The list is used up: tell the admins once (the log entry stops a repeat in the next hourly runs)
        for a in (u for u in users if u.get("role") == "admin" and u.get("email")):
            send_simple(sender, a["email"], "NL Oefenbank: “Haftanın Hollandacası” listesi bitti", "Yeni haftalar gerekli",
                        "data/weekbrief.json dosyasındaki bütün haftalar gönderildi. Bu hafta e-posta gitmedi; yeni haftalar eklenince devam eder.",
                        "Bu bilgi e-postası sadece adminlere gönderilir.")
        print("brief: no weeks left")
        if not dry_run:
            log_col.document(f"brief-{today}").set({"job": "brief", "date": today, "week_id": None, "sent_at": iso(now), "mails": 0})
        return
    # "Sitede yeni": the oldest lines not shown yet, at most 3; the rest waits for the next briefs
    nieuw = nieuw_queue(data, logs, now)
    subs = {u["email"]: u for u in users if is_approved(u) and u.get("email") and wants_brief(u)}
    tanitim = pick_tanitim([x.get("tanitim") for x in logs])
    # This week's word study (word, daily-speech pattern, idiom): each entry once, the oldest due first
    wsent, wall = woord_sent_ids(db), load_woord()["woorden"]
    woorden = [x for x in (pick_woord(wall, wsent, today, k) for k in ("woord", "kalip", "deyim")) if x]
    for email in sorted(subs):
        plain, inner = brief_mail(week, nieuw, f"Merhaba {first_name(subs[email])},", tanitim, woorden)
        body = plain + f"\n\n--\nNL Oefenbank · {SITE}\n{NOTE_BRIEF}\nAbonelikten çık: {SITE}profile.html"
        sender.send(email, f"🇳🇱 Haftanın Hollandacası: {word_entry(week['deyim'])['nl']}", body, html_body=html_wrap("Haftanın Hollandacası", inner, NOTE_BRIEF))
    print(f"brief: {week['id']} -> {len(subs)} recipients, {len(nieuw)} new-on-site lines, word study {[x['id'] for x in woorden]}")
    if not dry_run:
        log_col.document(f"brief-{today}").set({"job": "brief", "date": today, "week_id": week["id"], "sent_at": iso(now), "mails": len(subs),
                                                 "tanitim": tanitim["id"] if tanitim else None,
                                                 "nieuw_keys": [nieuw_key(n) for n in nieuw],
                                                 "woord_ids": [x["id"] for x in woorden]})


# ---------- daily reminder: who did what today (adults, 16:00) ----------

DAILY_MAX = 3          # a mail goes to adults with this many activities today or fewer
DAILY_WINDOW = dt.timedelta(hours=4)   # a run later than this after 16:00 skips the day (the news would be stale)


def wants_daily(u):
    """Adults who switched it on in their profile (email_daily); off by default since Dec 2026."""
    return u.get("type") != "child" and u.get("email_daily") is True


def activity_names(att, titles):
    """Readable names of today's rounds, most frequent first: 'Edatlar ×2, Lezen I · Teksten'."""
    c = Counter(titles.get(a.get("module"), a.get("module") or "?") for a in att)
    return ", ".join(f"{t} ×{n}" if n > 1 else t for t, n in c.most_common())


def daily_text(u, mine, others, titles):
    """Mail of one person: what the others did today, then what this person did (or not)."""
    lines = [f"Merhaba {first_name(u)},", ""]
    if others:
        lines.append("Bugün sitede:")
        lines += [f"  • {first_name(o)}: {len(a)} etkinlik ({activity_names(a, titles)})" for o, a in others]
        lines.append("")
    if not mine:
        lines.append("Sen bugün henüz bir şey çözmedin. Günün yarışmaları seni bekliyor; birkaç dakika yeter.")
    else:
        lines.append(f"Sen bugün sadece şunları çözdün: {activity_names(mine, titles)}. Bir yarışma daha çözmeye ne dersin?")
    return "\n".join(lines)


def run_daily(db, sender, now, dry_run=False, force=False):
    local = now.astimezone(AMS)
    today = local.date().isoformat()
    log_ref = db.collection("mail_log").document(f"daily-{today}")
    if not force and log_ref.get().exists:
        print(f"daily: already sent for {today}")
        return
    titles = module_titles()
    for g in json.loads((ROOT / "data" / "oyunlar.json").read_text(encoding="utf-8"))["dagelijks"]:
        titles.setdefault("oyun-" + g["id"], g["title"])
    titles.setdefault("slimspel-woordle", "Woordle · Hollandaca")
    start = iso(local.replace(hour=0, minute=0, second=0, microsecond=0))
    users = {d.id: d.to_dict() for d in db.collection("users").stream()}
    adults = {uid: u for uid, u in users.items() if is_approved(u) and u.get("type") != "child"}
    today_att = {uid: [d.to_dict() for d in where_gte(db.collection("users").document(uid).collection("attempts"), "finished_at", start).stream()]
                 for uid in adults}
    busy = sorted(((u, today_att[uid]) for uid, u in adults.items() if today_att[uid]), key=lambda x: -len(x[1]))
    count = 0
    for uid, u in adults.items():
        mine = today_att[uid]
        if not u.get("email") or not wants_daily(u) or len(mine) > DAILY_MAX:
            continue
        others = [(o, a) for o, a in busy if o is not u][:10]
        send_simple(sender, u["email"], "NL Oefenbank: bugün kim ne çözdü?", "Bugün sitede",
                    daily_text(u, mine, others, titles), NOTE_DAILY, link=SITE + "#oyunlar", link_label="Uitdaging van de dag")
        count += 1
    print(f"daily: {count} mails ({len(busy)} adults active today)")
    if not dry_run:
        log_ref.set({"job": "daily", "date": today, "sent_at": iso(now), "mails": count})


# ---------- Turkish books: results of the day for the linked parent ----------

BOOK_MODULES = ("kitaplar", "kitaplar-yazi")   # rounds with a score, and texts without one (kids/kitaplar.html)


def wants_kitap(u):
    """The parent's own switch on the profile page; on by default (the parent can turn it off)."""
    return u.get("email_kitap", True) is not False


def book_index():
    """From data/kitaplar.json: question id -> question, and test id -> (label, a question to talk about)."""
    data = json.loads((ROOT / "data" / "kitaplar.json").read_text(encoding="utf-8"))
    questions, tests = {}, {}
    for k in data["kitaplar"]:
        for b in k["bolumler"]:
            name = f"{k['baslik']}, {b['no']}. bölüm"
            talk = b["dusun"]
            tests[f"{k['id']}-{b['id']}"] = (f"{name}: sorular", talk)
            tests[f"{k['id']}-{b['id']}-sira"] = (f"{name}: olayları sırala", talk)
            tests[f"{k['id']}-{b['id']}-ozet"] = (f"{name}: kendi özeti", talk)
            tests[f"{k['id']}-{b['id']}-dusun"] = (f"{name}: düşün ve konuş", talk)
            questions.update({q["id"]: q for q in b["sorular"]})
        for x in k.get("ekler", []):
            tests[f"{k['id']}-{x['id']}"] = (f"{k['baslik']}: {x['baslik']}", [])
            questions.update({q["id"]: q for q in x["sorular"]})
        tests[f"{k['id']}-kitap-degerlendirme"] = (f"{k['baslik']}: kitap değerlendirmesi", [])
    return questions, tests


def kitap_text(new, everything, questions, tests, day):
    """Body of the mail: per exercise the first try ever (that shows whether the chapter was read) and today's rounds,
    the questions that went wrong today with the right answer, what was written, and one question to talk about."""
    lines, wrong, talk = [], {}, []
    by_test = {}
    for a in sorted(new, key=lambda a: a["finished_at"]):
        by_test.setdefault(a.get("test") or "", []).append(a)
    written = []
    for t, rounds in by_test.items():
        label, ask = tests.get(t, (rounds[0].get("title") or t, []))
        talk += [q for q in ask if q not in talk]
        if rounds[0].get("module") == "kitaplar-yazi":
            written.append(f"  • {label}")
            continue
        first = min((a for a in everything if a.get("test") == t), key=lambda a: a["finished_at"], default=rounds[0])
        line = f"  • {label}: {rounds[0]['score']}/{rounds[0]['total']}"
        if first["finished_at"] == rounds[0]["finished_at"]:
            line += " (ilk deneme)"
        else:
            line += f" (ilk denemesi: {first['score']}/{first['total']})"
        if len(rounds) > 1:
            line += f", toplam {len(rounds)} tur, sonuncusu {rounds[-1]['score']}/{rounds[-1]['total']}"
        lines.append(line)
        for a in rounds:
            for an in a.get("answers") or []:
                q = questions.get(an.get("qid"))
                if q and not an.get("correct"):
                    wrong[an["qid"]] = q
    out = []
    if lines:
        out.append("Sonuçlar:\n" + "\n".join(lines))
    if wrong:
        rows = [f"  • {q['soru']}\n    Doğrusu: {q['dogru']}" + (f" (s. {q['sayfa']})" if q.get("sayfa") else "") for q in list(wrong.values())[:6]]
        more = f"\n  … ve {len(wrong) - 6} soru daha" if len(wrong) > 6 else ""
        out.append("Yanlış yaptığı sorular:\n" + "\n".join(rows) + more)
    if written:
        out.append("Yazdıkları (sitede okuyabilirsin):\n" + "\n".join(written))
    if talk:
        out.append("Birlikte konuşun:\n  " + talk[day.toordinal() % len(talk)])
    return "\n\n".join(out)


def run_kitap(db, sender, now, dry_run=False, force=False):
    """One mail per child per day to the linked parent, only when the child finished something in the books since the
    previous run. Sent in the evening instead of after every round: a child often does several rounds in a row."""
    today = now.astimezone(AMS).date()
    log_col = db.collection("mail_log")
    log_ref = log_col.document(f"kitap-{today.isoformat()}")
    if not force and log_ref.get().exists:
        print(f"kitap: already sent for {today}")
        return
    # Since the last run; a missed evening is made up the next day, but never more than two days back
    logs = [x.get("sent_at", "") for x in (d.to_dict() for d in log_col.stream()) if x.get("job") == "kitap"]
    oldest = iso(now - dt.timedelta(hours=48 if logs else 24))
    since = max([oldest] + logs)
    users = {d.id: d.to_dict() for d in db.collection("users").stream()}
    questions, tests = book_index()
    count = 0
    for uid, u in users.items():
        parent = users.get(u.get("parent_uid") or "")
        if u.get("type") != "child" or not is_approved(u) or not parent or not is_approved(parent) or not parent.get("email") or not wants_kitap(parent):
            continue
        col = db.collection("users").document(uid).collection("attempts")
        # Compared as text by Firestore; the site writes the same UTC format (…Z)
        if not any(a.to_dict().get("module") in BOOK_MODULES and a.to_dict()["finished_at"] > since for a in where_gte(col, "finished_at", since).stream()):
            continue
        everything = [a for a in (d.to_dict() for d in where_gte(col, "finished_at", "2026-12-28").stream()) if a.get("module") in BOOK_MODULES]
        new = [a for a in everything if a["finished_at"] > since]
        name = first_name(u) if u.get("name") else "Çocuğun"
        send_simple(sender, parent["email"], f"NL Oefenbank: {name} kitap çalışması yaptı", f"{name} kitap çalışması yaptı",
                    f"Merhaba {first_name(parent)},\n\n{kitap_text(new, everything, questions, tests, today)}", NOTE_KITAP,
                    link=f"{SITE}kids/kitaplar.html", link_label="Bütün sonuçları gör")
        count += 1
    print(f"kitap: {count} mails, rounds since {since}")
    if not dry_run:
        log_ref.set({"job": "kitap", "date": today.isoformat(), "sent_at": iso(now), "mails": count})


# ---------- test: preview mails to one address ----------

def run_test(db, sender, now, to):
    """Send the mails people would get, to one address only. Nothing is written to Firestore."""
    sent = [d.to_dict() for d in db.collection("nieuws_sent").stream()]
    item = pick_news(load_news(), sent)
    plain, html_body = news_html(item, now.astimezone(AMS).strftime("%d-%m-%Y"), greeting="Merhaba Test,")
    sender.send(to, f"[TEST] 🇳🇱 Nieuws #{item.get('nr', '')}: {item['titel']}", plain, html_body=html_body)

    # Weekly summary: the first admin's real numbers of the last 7 days, as an example
    users = [(d.id, d.to_dict()) for d in db.collection("users").stream()]
    uid, u = next(((i, x) for i, x in users if x.get("role") == "admin"), (None, {"name": "Test"}))
    att = []
    if uid:
        cutoff = iso(now - dt.timedelta(days=7))
        att = [d.to_dict() for d in where_gte(db.collection("users").document(uid).collection("attempts"), "finished_at", cutoff).stream()]
    summary = weekly_text(u, att, module_titles(), now.astimezone(AMS).date())
    send_simple(sender, to, "[TEST] NL Oefenbank: haftalık özetin", "Haftalık özetin",
                f"Merhaba {first_name(u)},\n\n{summary}", NOTE_WEEKLY, link=SITE, link_label="Çalışmaya devam et")

    text = (f"Merhaba {first_name(u)},\n\nNL Oefenbank hesabın onaylandı. Artık siteye girip alıştırmalara başlayabilirsin.\n\n"
            "Her pazartesi bir haber, her perşembe “Haftanın Hollandacası” e-postası alacaksın. Diğer e-postaları Profil sayfasından açabilirsin.")
    send_simple(sender, to, "[TEST] NL Oefenbank: hesabın onaylandı", "Hesabın onaylandı", text, NOTE_ACCOUNT, link=SITE, link_label="Siteye git")
    # "Haftanın Hollandacası": the week that would go out next
    logs = [x for x in (d.to_dict() for d in db.collection("mail_log").stream()) if x.get("job") == "brief"]
    data = load_brief()
    sent_ids = {x.get("week_id") for x in logs}
    week = pick_week(data["weken"], sent_ids, now.astimezone(AMS).date().isoformat()) \
        or min((w for w in data["weken"] if w["id"] not in sent_ids), key=lambda w: w["datum"], default=None)
    wsent, wall = woord_sent_ids(db), load_woord()["woorden"]
    nxt_of = lambda k: min((x for x in wall if soort(x) == k and x["id"] not in wsent), key=lambda x: x["datum"], default=None)
    woorden = [x for x in (nxt_of(k) for k in ("woord", "kalip", "deyim")) if x]
    if week:
        plain, inner = brief_mail(week, nieuw_queue(data, logs, now), f"Merhaba {first_name(u)},", pick_tanitim([x.get("tanitim") for x in logs]), woorden)
        sender.send(to, f"[TEST] 🇳🇱 Haftanın Hollandacası: {word_entry(week['deyim'])['nl']}", plain, html_body=html_wrap("Haftanın Hollandacası", inner, NOTE_BRIEF))
    print(f"test: {4 if week else 3} preview mails sent (next news item: #{item.get('nr')} {item['id']}; next brief: {week and week['id']}; word study {[x['id'] for x in woorden]})")


# ---------- entry point ----------

# ---------- yearly: children move up one groep in the summer ----------

GROEP_MAX = 8  # groep 8 is the last year of primary school: stays 8


def run_groep_up(db, sender, now, dry_run=False, force=False):
    """Once a year, in August (summer holiday everywhere), every child account goes up one groep:
    groep5 -> groep6. Groep 8 stays. A log document (mail_log/groep-{year}) makes sure it runs once a year,
    and each account remembers the year (groep_up_year) so it can never move up twice.
    Only in August, so a deploy in another month never moves anyone by accident.
    force (manual run): ignore the month and the log; use it with --dry-run to see what would change."""
    local = now.astimezone(AMS)
    year = local.year
    log_ref = db.collection("mail_log").document(f"groep-{year}")
    if not force:
        if local.month != 8:
            return
        if log_ref.get().exists:
            return
    changes = []
    for d in db.collection("users").stream():
        u = d.to_dict()
        g = u.get("groep") or ""
        if u.get("type") != "child" or not re.fullmatch(r"groep[1-8]", g) or u.get("groep_up_year") == year:
            continue
        n = int(g[5:])
        if n >= GROEP_MAX:
            continue
        new = f"groep{n + 1}"
        changes.append((u.get("name") or u.get("email") or d.id, g, new))
        print(f"groep-up: {changes[-1][0]}: {g} -> {new}{' (dry run)' if dry_run else ''}")
        if not dry_run:
            d.reference.update({"groep": new, "groep_up_year": year})

    # Tell the admins what changed
    admins = [u for u in (x.to_dict() for x in db.collection("users").stream()) if u.get("role") == "admin" and u.get("email")]
    if changes:
        lines = "\n".join(f"  • {name}: Groep {old[5:]} → Groep {new[5:]}" for name, old, new in changes)
        text = (f"Yeni okul yılı: {len(changes)} öğrenci hesabının grubu bir artırıldı.\n\n{lines}\n\n"
                "Bir hata varsa çocuğun profil sayfasından düzeltilebilir.")
    else:
        text = "Yeni okul yılı: grubu artırılacak öğrenci hesabı bulunmadı (grup seçilmemiş ya da Groep 8)."
    for a in admins:
        send_simple(sender, a["email"], "NL Oefenbank: öğrenciler bir üst gruba geçti", "Yeni okul yılı", text,
                    "Bu bilgi e-postası sadece adminlere gönderilir.")
    if not dry_run and not force:
        log_ref.set({"job": "groep-up", "year": year, "ran_at": iso(now), "changes": len(changes)})


# ---------- wishes ("istek kutusu", js/talep.js): weekly summary to the admins ----------

TALEP_SOORT = {"kelime": "Kelime", "deyim": "Deyim", "kalip": "Konuşma kalıbı", "konu": "Konu", "diger": "Diğer"}


def talep_text(rows):
    """Plain text of the summary: one block per wish, screenshots only mentioned (they are seen in the admin panel)."""
    out = [f"Bu hafta {len(rows)} yeni istek geldi.", ""]
    for r in rows:
        shots = sum(1 for k in ("ss1", "ss2") if r.get(k))
        when = r["created_at"].astimezone(AMS).strftime("%d-%m") if hasattr(r.get("created_at"), "astimezone") else ""
        out += [f"• {r.get('name') or '-'} · {TALEP_SOORT.get(r.get('soort'), r.get('soort'))} · {when}" + (f" · {shots} ekran görüntüsü" if shots else ""),
                "  " + r.get("tekst", "").strip().replace("\n", "\n  "), ""]
    return "\n".join(out)


def run_talep(db, sender, now, dry_run=False, force=False):
    """Mails the admins the wishes that are still open and arrived since the last summary. Nothing new: no mail."""
    log_col = db.collection("mail_log")
    logs = [x for x in (d.to_dict() for d in log_col.stream()) if x.get("job") == "talep"]
    since = max((x.get("sent_at", "") for x in logs), default="")
    rows = [d.to_dict() for d in db.collection("talepler").stream()]
    new = [r for r in rows if r.get("status") != "yapildi" and hasattr(r.get("created_at"), "isoformat") and iso(r["created_at"]) > since]
    new.sort(key=lambda r: r["created_at"])
    today = now.astimezone(AMS).date().isoformat()
    admins = sorted({u["email"] for u in (x.to_dict() for x in db.collection("users").stream()) if u.get("role") == "admin" and u.get("email")})
    print(f"talep: {len(new)} new since {since or 'start'} -> {len(admins)} admins")
    if new and not dry_run:
        for a in admins:
            send_simple(sender, a, f"İstek kutusu: {len(new)} yeni istek", "İstek kutusu", talep_text(new), NOTE_TALEP,
                        link=f"{SITE}admin.html#bugun", link_label="Panelde gör")
    if not dry_run:
        log_col.document(f"talep-{today}").set({"job": "talep", "date": today, "sent_at": iso(now), "mails": len(admins) if new else 0, "count": len(new)})


def optin_reset_once(db, now, dry_run=False):
    """Dec 2026: the daily reminder and the weekly summary became opt-in. Once, switch both off for every existing
    account (most had them on only because that was the default); a flag in settings/mail_optin stops a repeat.
    After this, only people (or parents) who switch them on in the profile get them."""
    flag = db.collection("settings").document("mail_optin")
    snap = flag.get()
    if snap.exists and (snap.to_dict() or {}).get("reset_2026_12"):
        return
    n = 0
    for d in db.collection("users").stream():
        u = d.to_dict() or {}
        if u.get("email_daily") is not False or u.get("email_weekly") is not False:
            n += 1
            if not dry_run:
                d.reference.update({"email_daily": False, "email_weekly": False})
    print(f"optin reset: daily reminder and weekly summary switched off for {n} accounts")
    if not dry_run:
        flag.set({"reset_2026_12": iso(now), "accounts": n})


def run_scheduled(db, sender, now, dry_run=False):
    """The hourly job: always the quick checks, plus news/weekly/brief when the schedule says so."""
    sender.job = "hourly"
    run_hourly(db, sender, now, dry_run=dry_run)
    optin_reset_once(db, now, dry_run=dry_run)
    sched = load_schedule(db)
    print(f"schedule: {sched} | now {now.astimezone(AMS):%a %H:%M} Amsterdam")
    news_dates = [d.to_dict().get("date", "") for d in db.collection("nieuws_sent").stream()]
    mail_log = [d.to_dict() for d in db.collection("mail_log").stream()]
    weekly_dates = [x.get("date", "") for x in mail_log if x.get("job") == "weekly"]
    brief_dates = [x.get("date", "") for x in mail_log if x.get("job") == "brief"]
    talep_dates = [x.get("date", "") for x in mail_log if x.get("job") == "talep"]
    daily_dates = [x.get("date", "") for x in mail_log if x.get("job") == "daily"]
    if is_due(sched["news"], now, news_dates):
        sender.job = "news"
        run_news(db, sender, now, dry_run=dry_run)
    if is_due(sched["weekly"], now, weekly_dates):
        sender.job = "weekly"
        run_weekly(db, sender, now, dry_run=dry_run)
    if is_due(sched["brief"], now, brief_dates):
        sender.job = "brief"
        run_brief(db, sender, now, dry_run=dry_run)
    if is_due(sched["talep"], now, talep_dates):
        sender.job = "talep"
        run_talep(db, sender, now, dry_run=dry_run)
    if is_due(sched["daily"], now, daily_dates) and now - last_slot(sched["daily"], now) <= DAILY_WINDOW:
        sender.job = "daily"
        run_daily(db, sender, now, dry_run=dry_run)
    kitap_dates = [x.get("date", "") for x in mail_log if x.get("job") == "kitap"]
    if is_due(sched["kitap"], now, kitap_dates) and now - last_slot(sched["kitap"], now) <= dt.timedelta(hours=2):
        sender.job = "kitap"
        run_kitap(db, sender, now, dry_run=dry_run)
    sender.job = "groep"
    run_groep_up(db, sender, now, dry_run=dry_run)  # does nothing outside August


def env_or_stop(names):
    """Missing secrets: explain in the Actions log and stop without failing the run
    (a red run every hour only floods the inbox with failure mails)."""
    missing = [n for n in names if not os.environ.get(n, "").strip()]
    if missing:
        print(f"::warning::Mailer skipped: GitHub secret(s) missing or empty: {', '.join(missing)}. "
              "Add them under Settings > Secrets and variables > Actions.")
        raise SystemExit(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["hourly", "news", "weekly", "brief", "talep", "daily", "kitap", "test", "groep"], required=True,
                    help="hourly = scheduled run; news/weekly/brief = send that job now, ignoring the schedule; test = previews to one address; "
                         "groep = move children up one groep now (use with --dry-run to only see what would change)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.mode == "test":
        args.dry_run = False  # a test always sends, but only to the test address
    env_or_stop(["FIREBASE_SERVICE_ACCOUNT"] + ([] if args.dry_run else ["GMAIL_USER", "GMAIL_APP_PASSWORD"]))
    try:
        info = json.loads(os.environ["FIREBASE_SERVICE_ACCOUNT"])
    except json.JSONDecodeError as e:
        print(f"::error::FIREBASE_SERVICE_ACCOUNT is not valid JSON ({e.msg}). Paste the whole key file content into the secret.")
        raise SystemExit(1)

    import firebase_admin
    from firebase_admin import credentials, firestore

    firebase_admin.initialize_app(credentials.Certificate(info))
    db = firestore.client()

    sender = LoggingSender(PrintSender() if args.dry_run else GmailSender(os.environ["GMAIL_USER"].strip(), os.environ["GMAIL_APP_PASSWORD"].replace(" ", "")))
    now = dt.datetime.now(dt.timezone.utc)
    sender.job = {"hourly": "hourly", "weekly": "weekly"}.get(args.mode, args.mode)
    if args.mode == "hourly":
        run_scheduled(db, sender, now, dry_run=args.dry_run)
    elif args.mode == "test":
        run_test(db, sender, now, os.environ.get("TEST_TO", "").strip() or os.environ["GMAIL_USER"].strip())
    elif args.mode == "news":
        run_news(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "talep":
        run_talep(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "brief":
        run_brief(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "daily":
        run_daily(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "kitap":
        run_kitap(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "groep":
        run_groep_up(db, sender, now, dry_run=args.dry_run, force=True)
    else:
        run_weekly(db, sender, now, dry_run=args.dry_run, force=True)
    if not args.dry_run:
        save_sent(db, sender, now)
    print(f"done: mode={args.mode} dry_run={args.dry_run}")


if __name__ == "__main__":
    main()
