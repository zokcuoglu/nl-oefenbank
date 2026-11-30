"""Mailer job for NL Oefenbank (runs in GitHub Actions, see .github/workflows/mailer.yml).

The workflow runs this every hour (--mode hourly). Each run:
  1. "hesabın onaylandı" mail to newly approved accounts + queued announcements
  2. the news mail, when the admin schedule says so (default: Monday 08:00, Amsterdam time);
     logged in nieuws_sent/{date}
  3. the weekly summary, when the schedule says so (default: Sunday 18:00); logged in mail_log/weekly-{date}
  4. "Haftanın Hollandacası" for adults (an idiom, a word, a culture note, what is new on the site),
     when the schedule says so (default: Thursday 19:00); content in data/weekbrief.json, logged in mail_log/brief-{date}
  5. "Kelime incelemesi" for adults (one word taken apart: parts, history, relatives), when the schedule says so
     (default: Tuesday 19:00); content in data/woordstudie.json, logged in mail_log/woord-{date}
  6. the daily Lezen mails for adults preparing for the Lezen exam (default every day 07:00 and 19:00): yesterday's
     wrong answers explained, today's summary, a tip and a reading piece (see scripts/lezen_mail.py);
     logged in mail_log/lezen_ochtend-{date} and mail_log/lezen_aksam-{date}
The schedule lives in Firestore settings/mail and is edited on the admin page.
Manual runs can force one job: --mode news, --mode weekly, --mode brief or --mode woord (ignores the schedule).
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

import lezen_mail   # daily Lezen mails (same folder)
from collections import Counter
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://zokcuoglu.github.io/nl-oefenbank/"
ROOT = Path(__file__).resolve().parent.parent
AMS = ZoneInfo("Europe/Amsterdam")
NOTE_WEEKLY = "Haftalık özeti istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_NEWS_MAIL = "Haftalık haberi istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_NEWS = "Bu duyuru NL Oefenbank üyelerine gönderildi."
NOTE_WOORD = "“Kelime incelemesi” e-postasını istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_TALEP = "Bu özet sadece adminlere gider. Zamanını yönetim panelinin E-posta sekmesinden değiştirebilirsin."
NOTE_BRIEF = "“Haftanın Hollandacası”nı istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_DAILY = "Bu günlük hatırlatmayı istemiyorsan sitede Profil sayfasından kapatabilirsin."
NOTE_LEZEN = "Lezen sınavına kadar günde iki kez gelir, sınav gününden sonra durur. İstemiyorsan Profil sayfasından kapatabilirsin."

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
                    "Haftada bir, o haftanın kısa bir özetini e-postayla alacaksın.")
            send_simple(sender, u["email"], "NL Oefenbank: hesabın onaylandı", "Hesabın onaylandı", text, NOTE_WEEKLY,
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
                    "woord": {"enabled": True, "weekday": 2, "hour": 19},
                    "talep": {"enabled": True, "weekday": 1, "hour": 9},
                    # weekday 0 = every day
                    "daily": {"enabled": True, "weekday": 0, "hour": 16},
                    "lezen_ochtend": {"enabled": True, "weekday": 0, "hour": 7},
                    "lezen_aksam": {"enabled": True, "weekday": 0, "hour": 19}}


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
    """Profile checkbox, on by default for adults (like the weekly summary); email_daily is its old name."""
    return bool(u.get("email_news", u.get("email_daily", True)))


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

        if u.get("email_weekly", True):
            send_simple(sender, u["email"], "NL Oefenbank: haftalık özetin", "Haftalık özetin",
                        f"Merhaba {first_name(u)},\n\n{summary}", NOTE_WEEKLY, link=SITE, link_label="Çalışmaya devam et")
            count += 1

        # Children: the linked parent gets a copy (once, even if they share an e-mail address)
        parent = users.get(u.get("parent_uid") or "")
        if u.get("type") == "child" and parent and parent.get("email") and parent["email"] != u["email"]:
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


def brief_mail(week, nieuw, greeting, tanitim=None):
    """Plain text and HTML of one brief. nieuw = list of {tekst, href} to show under "Sitede yeni";
    tanitim = one game or kids section to introduce this week."""
    d, w, c, pr = word_entry(week["deyim"]), word_entry(week["woord"]), week["cultuur"], week["probeer"]
    link = lambda href: SITE + (href or "")
    plain = [greeting, "",
             "HAFTANIN DEYİMİ", f"{d['nl']}  –  {d['tr']}"] + ([d["uitleg"]] if d["uitleg"] else []) + [
             f"Örnek: {d['voorbeeld']}", f"({d['voorbeeld_tr']})", link(d["href"]), "",
             f"HAFTANIN KELİMESİ ({w['niveau']})", f"{w['nl']}  –  {w['tr']}", f"Örnek: {w['voorbeeld']}", f"({w['voorbeeld_tr']})", link(w["href"]), "",
             f"HOLLANDA'DA: {c['titel']}", c["tekst"], ""]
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


# ---------- weekly word study: "Kelime incelemesi" (adults) ----------

def load_woord():
    return json.loads((ROOT / "data" / "woordstudie.json").read_text(encoding="utf-8"))


def soort(w):
    """Kind of entry in woordstudie.json: "woord" (default), "kalip" (daily-speech pattern) or "deyim" (idiom)."""
    return w.get("soort", "woord")


def pick_woord(words, sent_ids, today, kind="woord"):
    """The oldest entry of this kind whose date has come and that was not mailed yet. Unlike the brief, a missed
    one is not skipped: they are not tied to a season, so they go out one by one in order."""
    due = [w for w in words if soort(w) == kind and w["datum"] <= today and w["id"] not in sent_ids]
    return min(due, key=lambda w: w["datum"]) if due else None


def wants_woord(u):
    """Adults, on by default; switched off on the profile page (email_woord)."""
    return u.get("type") != "child" and bool(u.get("email_woord", True))


def extra_block(x):
    """Short part for a pattern (kalip) or idiom (deyim) under the word: what it means, one or two examples, link.
    Returns (plain lines, html)."""
    # patterns live on the daily-speech page, idioms on the word study page
    link = f"{SITE}woordstudie/?{'bolum=gunluk&' if soort(x) == 'kalip' else ''}w={x['id']}"
    head = "GÜNLÜK KONUŞMA: BU HAFTANIN KALIBI" if soort(x) == "kalip" else "BU HAFTANIN DEYİMİ"
    exs = x["voorbeelden"][:2]
    plain = ["", "—" * 20, head, f"{x['woord']}  –  {x['tr']}", x["kort"]] + [f"  • {e['nl']} ({e['tr']})" for e in exs] + [link]
    label = f'<div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:{C["muted"]};margin:0 0 6px">{esc(head.capitalize())}</div>'
    html = (f'<div style="border-top:1px solid #e5ddd0;margin:28px 0 0;padding-top:18px">' + label
            + f'<div style="font-size:20px;font-weight:700" lang="nl">{esc(x["woord"])}</div>'
            + f'<div style="margin:2px 0 8px">{esc(x["tr"])}</div>'
            + f'<div style="line-height:1.55;color:#333">{esc(x["kort"])}</div>'
            + "".join(f'<div style="margin:6px 0;line-height:1.5"><i lang="nl">{esc(e["nl"])}</i><br><span style="color:{C["muted"]};font-size:14px">{esc(e["tr"])}</span></div>' for e in exs)
            + f'<a href="{esc(link)}" style="color:{C["blue"]}">Tamamı ve 5 soru →</a></div>')
    return plain, html


def woord_mail(w, greeting, extras=()):
    """Plain text and HTML of one word study mail: the short version, the full page is on the site.
    extras: this week's pattern and idiom, added below the word in that order (pattern, idiom last)."""
    link = f"{SITE}woordstudie/?w={w['id']}"
    head = f"{w['lidwoord']} {w['woord']}".strip()
    rel = [v for v in w["verwant"] if v["taal"] != "Hollandaca"][:4]
    plain = [greeting, "", f"BU HAFTANIN KELİMESİ ({w['niveau']})", f"{head}  –  {w['tr']}", w["definitie"], "", w["kort"], "",
             ] + (["ANLAM ZİNCİRİ", "  " + " → ".join(k["nl"] for k in w["keten"]), ""] if w.get("keten") else []) + [
             "KELİMEYİ PARÇALA"] + [f"  • {p['deel']}: {p['uitleg']}" for p in w["opbouw"]] + ["",
             "AKRABALARI"] + [f"  • {v['taal']}: {v['woord']} ({v['uitleg']})" for v in rel] + ["",
             "AİLESİ"] + [f"  • {f['nl']} – {f['tr']}" for f in w["familie"][:4]] + ["",
             f"Örnek: {w['voorbeelden'][0]['nl']}", f"({w['voorbeelden'][0]['tr']})", "",
             "Kökeni, gramer notu ve 5 soru sitede:", link]

    label = lambda t: f'<div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:{C["muted"]};margin:22px 0 6px">{esc(t)}</div>'
    row = lambda a, b: f'<div style="margin:5px 0;line-height:1.5"><b lang="nl">{esc(a)}</b> <span style="color:{C["muted"]}">{esc(b)}</span></div>'
    inner = (f'<p style="margin:0 0 4px">{esc(greeting)}</p>'
             + label(f"Bu haftanın kelimesi · {w['niveau']}")
             + f'<div style="font-size:26px;font-weight:700;line-height:1.2" lang="nl">{esc(head)}</div>'
             + f'<div style="font-size:17px;margin:4px 0 2px">{esc(w["tr"])}</div>'
             + f'<div style="color:{C["muted"]};font-style:italic" lang="nl">{esc(w["definitie"])}</div>'
             + f'<p style="line-height:1.6;margin:14px 0 0">{esc(w["kort"])}</p>'
             + (label("Anlam zinciri") + f'<div style="font-size:16px;font-weight:700;line-height:1.6">{" → ".join(esc(k["nl"]) for k in w["keten"])}</div>'
                + "".join(row(k["nl"], k["uitleg"]) for k in w["keten"][1:]) if w.get("keten") else "")
             + (label("Dikkat") + f'<div style="line-height:1.55"><b>{esc(w["anders"]["titel"])}</b><br>{esc(w["anders"]["tekst"])}</div>' if w.get("anders") else "")
             + label("Kelimeyi parçala") + "".join(row(p["deel"], p["uitleg"]) for p in w["opbouw"])
             + label("Akrabaları") + "".join(row(f'{v["taal"]}: {v["woord"]}', v["uitleg"]) for v in rel)
             + label("Ailesi") + "".join(row(f["nl"], f["tr"]) for f in w["familie"][:4])
             + f'<div style="border-left:3px solid {C["accent"]};padding:4px 0 4px 12px;margin:18px 0 0"><span lang="nl" style="font-style:italic">{esc(w["voorbeelden"][0]["nl"])}</span>'
             + f'<br><span style="color:{C["muted"]};font-size:14px">{esc(w["voorbeelden"][0]["tr"])}</span></div>'
             + f'<p style="margin:18px 0 0;line-height:1.55">Kökeni, gramer notu, “bunu biliyor muydun?” ve 5 soru sitede.</p>'
             + button(link, "Kelimenin tamamını gör"))
    for x in sorted(extras, key=lambda x: soort(x) == "deyim"):   # pattern before idiom
        p2, h2 = extra_block(x)
        plain += p2
        inner += h2
    return "\n".join(plain), inner


def run_woord(db, sender, now, dry_run=False, force=False):
    today = now.astimezone(AMS).date().isoformat()
    log_col = db.collection("mail_log")
    logs = [x for x in (d.to_dict() for d in log_col.stream()) if x.get("job") == "woord"]
    if not force and any(x.get("date") == today for x in logs):
        print(f"woord: already sent for {today}")
        return
    words = load_woord()["woorden"]
    sent = {x.get("woord_id") for x in logs} | {i for x in logs for i in x.get("extra_ids", [])}
    w = pick_woord(words, sent, today)
    # This week's daily pattern and idiom ride along in the same mail (each only once, oldest due first)
    extras = [x for x in (pick_woord(words, sent, today, k) for k in ("kalip", "deyim")) if x]
    users = [d.to_dict() for d in db.collection("users").stream()]
    if not w and any(x["id"] not in sent for x in words if soort(x) == "woord"):
        print("woord: next word is not due yet")
        return
    if not w:
        # Every word was mailed: tell the admins once (the log entry stops a repeat in the next hourly runs)
        if any(x.get("date") == today or not x.get("woord_id") for x in logs):
            print("woord: list used up, admins already told")
            return
        for a in (u for u in users if u.get("role") == "admin" and u.get("email")):
            send_simple(sender, a["email"], "NL Oefenbank: “Kelime incelemesi” listesi bitti", "Yeni kelimeler gerekli",
                        "data/woordstudie.json dosyasındaki bütün kelimeler gönderildi. Bu hafta e-posta gitmedi; yeni kelime eklenince devam eder.",
                        "Bu bilgi e-postası sadece adminlere gönderilir.")
        print("woord: no words left")
        if not dry_run:
            log_col.document(f"woord-{today}").set({"job": "woord", "date": today, "woord_id": None, "sent_at": iso(now), "mails": 0})
        return
    subs = {u["email"]: u for u in users if is_approved(u) and u.get("email") and wants_woord(u)}
    for email in sorted(subs):
        plain, inner = woord_mail(w, f"Merhaba {first_name(subs[email])},", extras)
        body = plain + f"\n\n--\nNL Oefenbank · {SITE}\n{NOTE_WOORD}\nAbonelikten çık: {SITE}profile.html"
        sender.send(email, f"🔎 Kelime incelemesi: {w['woord']} ({w['tr'].split(' / ')[0].split(',')[0]})", body, html_body=html_wrap("Kelime incelemesi", inner, NOTE_WOORD))
    print(f"woord: {w['id']} + {[x['id'] for x in extras]} -> {len(subs)} recipients")
    if not dry_run:
        log_col.document(f"woord-{today}").set({"job": "woord", "date": today, "woord_id": w["id"], "extra_ids": [x["id"] for x in extras],
                                                 "sent_at": iso(now), "mails": len(subs)})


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
    return sorted(todo, key=lambda n: n["datum"])[:NIEUW_MAX]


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
    for email in sorted(subs):
        plain, inner = brief_mail(week, nieuw, f"Merhaba {first_name(subs[email])},", tanitim)
        body = plain + f"\n\n--\nNL Oefenbank · {SITE}\n{NOTE_BRIEF}\nAbonelikten çık: {SITE}profile.html"
        sender.send(email, f"🇳🇱 Haftanın Hollandacası: {word_entry(week['deyim'])['nl']}", body, html_body=html_wrap("Haftanın Hollandacası", inner, NOTE_BRIEF))
    print(f"brief: {week['id']} -> {len(subs)} recipients, {len(nieuw)} new-on-site lines")
    if not dry_run:
        log_col.document(f"brief-{today}").set({"job": "brief", "date": today, "week_id": week["id"], "sent_at": iso(now), "mails": len(subs),
                                                 "tanitim": tanitim["id"] if tanitim else None,
                                                 "nieuw_keys": [nieuw_key(n) for n in nieuw]})


# ---------- daily reminder: who did what today (adults, 16:00) ----------

DAILY_MAX = 3          # a mail goes to adults with this many activities today or fewer
DAILY_WINDOW = dt.timedelta(hours=4)   # a run later than this after 16:00 skips the day (the news would be stale)


def wants_daily(u):
    """Adults, on by default; switched off on the profile page (email_daily)."""
    return u.get("type") != "child" and bool(u.get("email_daily", True))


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


# ---------- daily Lezen mails (morning: yesterday's mistakes; evening: today's summary) ----------

LEZEN_WINDOW = dt.timedelta(hours=4)   # a run later than this after the slot skips it (a 07:00 mail at noon is no use)


def wants_lezen(u):
    """Adults, on by default; switched off on the profile page (email_lezen)."""
    return u.get("type") != "child" and bool(u.get("email_lezen", True))


def lezen_rounds(db, uid, since_iso):
    """Lezen rounds (B1 and A2) of one person since a moment, newest first."""
    att = [d.to_dict() for d in where_gte(db.collection("users").document(uid).collection("attempts"), "finished_at", since_iso).stream()]
    return [a for a in att if a.get("module") in lezen_mail.MODULES]


def run_lezen(db, sender, now, slot, dry_run=False, force=False, only_to=None, only_uid=None):
    """slot 0 = morning mail (yesterday's wrong answers), 1 = evening mail (today's summary).
    only_to/only_uid: test run, one preview of that person's mail to one address, nothing written."""
    job = ("lezen_ochtend", "lezen_aksam")[slot]
    local = now.astimezone(AMS)
    today = local.date()
    log_ref = db.collection("mail_log").document(f"{job}-{today.isoformat()}")
    if not force and not only_to and log_ref.get().exists:
        print(f"{job}: already sent for {today}")
        return
    sets = lezen_mail.load_sets()
    piece = lezen_mail.piece_for(lezen_mail.pieces(sets), today, slot)
    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
    day_start = midnight - dt.timedelta(days=1) if slot == 0 else midnight   # morning: yesterday; evening: today
    day_end = midnight if slot == 0 else midnight + dt.timedelta(days=1)
    count = 0
    for d in db.collection("users").stream():
        uid, u = d.id, d.to_dict()
        if only_uid and uid != only_uid:
            continue
        if not only_uid and (not is_approved(u) or not u.get("email") or not wants_lezen(u)):
            continue
        exam = lezen_mail.exam_date(u)
        if exam and exam < today and not only_uid:
            continue                                  # exam is over: no more Lezen mails
        if slot == 1 and exam == today and not only_uid:
            continue                                  # exam day: only the morning "succes" mail
        rounds = lezen_rounds(db, uid, iso(now - dt.timedelta(days=60)))
        if not rounds and not only_uid:
            continue                                  # never did Lezen: not preparing for it here
        if not exam and not only_uid and not any(a.get("finished_at", "") >= iso(now - dt.timedelta(days=lezen_mail.WITHOUT_DATE_DAYS)) for a in rounds):
            continue                                  # no exam date and not active lately
        in_day = [a for a in rounds if iso(day_start) <= a.get("finished_at", "") < iso(day_end)]
        if slot == 0:
            subject, plain, inner = lezen_mail.morning_mail(u, lezen_mail.wrong_answers(in_day, sets), today, exam, piece, sys.modules[__name__], rounds)
            title = "Lezen · günaydın"
        else:
            subject, plain, inner = lezen_mail.evening_mail(u, in_day, rounds, today, exam, piece, sets, sys.modules[__name__])
            title = "Lezen · bugünün özeti"
        to = only_to or u["email"]
        sender.send(to, ("[TEST] " if only_to else "") + subject, plain, html_body=html_wrap(title, inner, NOTE_LEZEN))
        count += 1
    print(f"{job}: {count} mails (piece {piece['id']})")
    if not dry_run and not only_to:
        log_ref.set({"job": job, "date": today.isoformat(), "sent_at": iso(now), "mails": count, "piece": piece["id"]})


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
            "Haftada bir, o haftanın kısa bir özetini e-postayla alacaksın.")
    send_simple(sender, to, "[TEST] NL Oefenbank: hesabın onaylandı", "Hesabın onaylandı", text, NOTE_WEEKLY, link=SITE, link_label="Siteye git")
    # "Haftanın Hollandacası": the week that would go out next
    logs = [x for x in (d.to_dict() for d in db.collection("mail_log").stream()) if x.get("job") == "brief"]
    data = load_brief()
    sent_ids = {x.get("week_id") for x in logs}
    week = pick_week(data["weken"], sent_ids, now.astimezone(AMS).date().isoformat()) \
        or min((w for w in data["weken"] if w["id"] not in sent_ids), key=lambda w: w["datum"], default=None)
    if week:
        plain, inner = brief_mail(week, nieuw_queue(data, logs, now), f"Merhaba {first_name(u)},")
        sender.send(to, f"[TEST] 🇳🇱 Haftanın Hollandacası: {word_entry(week['deyim'])['nl']}", plain, html_body=html_wrap("Haftanın Hollandacası", inner, NOTE_BRIEF))
    # "Kelime incelemesi": the word that would go out next (even if its date is still ahead)
    wl = [x for x in (d.to_dict() for d in db.collection("mail_log").stream()) if x.get("job") == "woord"]
    wlogs = {x.get("woord_id") for x in wl} | {i for x in wl for i in x.get("extra_ids", [])}
    allw = load_woord()["woorden"]
    nxt_of = lambda k: min((x for x in allw if soort(x) == k and x["id"] not in wlogs), key=lambda x: x["datum"], default=None)
    nxt = nxt_of("woord")
    if nxt:
        plain, inner = woord_mail(nxt, f"Merhaba {first_name(u)},", [x for x in (nxt_of("kalip"), nxt_of("deyim")) if x])
        sender.send(to, f"[TEST] 🔎 Kelime incelemesi: {nxt['woord']}", plain, html_body=html_wrap("Kelime incelemesi", inner, NOTE_WOORD))
    print(f"test: next word study: {nxt and nxt['id']}")
    # Lezen mails: the first admin's own real answers (yesterday's mistakes / today's rounds)
    if uid:
        run_lezen(db, sender, now, 0, only_to=to, only_uid=uid)
        run_lezen(db, sender, now, 1, only_to=to, only_uid=uid)
    print(f"test: {4 if week else 3} preview mails sent (next news item: #{item.get('nr')} {item['id']}; next brief: {week and week['id']})")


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


def run_scheduled(db, sender, now, dry_run=False):
    """The hourly job: always the quick checks, plus news/weekly/brief when the schedule says so."""
    sender.job = "hourly"
    run_hourly(db, sender, now, dry_run=dry_run)
    sched = load_schedule(db)
    print(f"schedule: {sched} | now {now.astimezone(AMS):%a %H:%M} Amsterdam")
    news_dates = [d.to_dict().get("date", "") for d in db.collection("nieuws_sent").stream()]
    mail_log = [d.to_dict() for d in db.collection("mail_log").stream()]
    weekly_dates = [x.get("date", "") for x in mail_log if x.get("job") == "weekly"]
    brief_dates = [x.get("date", "") for x in mail_log if x.get("job") == "brief"]
    woord_dates = [x.get("date", "") for x in mail_log if x.get("job") == "woord"]
    talep_dates = [x.get("date", "") for x in mail_log if x.get("job") == "talep"]
    daily_dates = [x.get("date", "") for x in mail_log if x.get("job") == "daily"]
    lezen_dates = {j: [x.get("date", "") for x in mail_log if x.get("job") == j] for j in ("lezen_ochtend", "lezen_aksam")}
    if is_due(sched["news"], now, news_dates):
        sender.job = "news"
        run_news(db, sender, now, dry_run=dry_run)
    if is_due(sched["weekly"], now, weekly_dates):
        sender.job = "weekly"
        run_weekly(db, sender, now, dry_run=dry_run)
    if is_due(sched["brief"], now, brief_dates):
        sender.job = "brief"
        run_brief(db, sender, now, dry_run=dry_run)
    if is_due(sched["woord"], now, woord_dates):
        sender.job = "woord"
        run_woord(db, sender, now, dry_run=dry_run)
    if is_due(sched["talep"], now, talep_dates):
        sender.job = "talep"
        run_talep(db, sender, now, dry_run=dry_run)
    if is_due(sched["daily"], now, daily_dates) and now - last_slot(sched["daily"], now) <= DAILY_WINDOW:
        sender.job = "daily"
        run_daily(db, sender, now, dry_run=dry_run)
    for slot, job in enumerate(("lezen_ochtend", "lezen_aksam")):
        if is_due(sched[job], now, lezen_dates[job]) and now - last_slot(sched[job], now) <= LEZEN_WINDOW:
            sender.job = job
            run_lezen(db, sender, now, slot, dry_run=dry_run)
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
    ap.add_argument("--mode", choices=["hourly", "news", "weekly", "brief", "woord", "talep", "daily", "lezen_ochtend", "lezen_aksam", "test", "groep"], required=True,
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
    elif args.mode == "woord":
        run_woord(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "brief":
        run_brief(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode == "daily":
        run_daily(db, sender, now, dry_run=args.dry_run, force=True)
    elif args.mode in ("lezen_ochtend", "lezen_aksam"):
        run_lezen(db, sender, now, 0 if args.mode == "lezen_ochtend" else 1, dry_run=args.dry_run, force=True)
    elif args.mode == "groep":
        run_groep_up(db, sender, now, dry_run=args.dry_run, force=True)
    else:
        run_weekly(db, sender, now, dry_run=args.dry_run, force=True)
    if not args.dry_run:
        save_sent(db, sender, now)
    print(f"done: mode={args.mode} dry_run={args.dry_run}")


if __name__ == "__main__":
    main()
