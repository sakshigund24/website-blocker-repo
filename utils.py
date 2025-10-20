# utils.py
import os, platform, hashlib, secrets, time, smtplib, yaml, requests
from email.mime.text import MIMEText
from typing import List, Tuple

CONFIG_PATH = "config.yaml"
if not os.path.exists(CONFIG_PATH):
    raise FileNotFoundError("config.yaml missing! Copy example and fill it.")

with open(CONFIG_PATH, "r") as f:
    CONFIG = yaml.safe_load(f)

VT_API_KEY = CONFIG.get("virus_total_api_key", "")
LOG_FILE = CONFIG.get("log_file", "logs/actions.log")

os.makedirs(os.path.dirname(LOG_FILE) or ".", exist_ok=True)

_current_pw_hash = None
_current_pw_expiry = 0


def get_hosts_path():
    return r"C:\Windows\System32\drivers\etc\hosts" if platform.system() == "Windows" else "/etc/hosts"


def generate_random_password(length=10):
    global _current_pw_hash, _current_pw_expiry
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()"
    pw = "".join(secrets.choice(chars) for _ in range(length))
    _current_pw_hash = hashlib.sha256(pw.encode()).hexdigest()
    _current_pw_expiry = time.time() + CONFIG.get("temp_password_valid_seconds", 900)
    return pw


def verify_password(entered):
    if not _current_pw_hash or time.time() > _current_pw_expiry:
        return False
    return hashlib.sha256(entered.encode()).hexdigest() == _current_pw_hash


def send_email(subject, body, to_addr=None) -> Tuple[bool, str]:
    email_cfg = CONFIG.get("email", {})
    server, port = email_cfg.get("smtp_server"), email_cfg.get("smtp_port")
    username, password = email_cfg.get("username"), email_cfg.get("password")
    from_addr = email_cfg.get("from_addr")

    if not all([server, port, username, password, from_addr]):
        return False, "Email settings missing in config.yaml"

    if not to_addr:
        to_addr = email_cfg.get("to_addr", from_addr)

    try:
        msg = MIMEText(body)
        msg["Subject"], msg["From"], msg["To"] = subject, from_addr, to_addr
        smtp = smtplib.SMTP(server, int(port), timeout=30)
        smtp.starttls()
        smtp.login(username, password)
        smtp.sendmail(from_addr, [to_addr], msg.as_string())
        smtp.quit()
        return True, "Sent"
    except Exception as e:
        return False, str(e)


def log_action(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


def vt_check_url(url):
    if not VT_API_KEY:
        raise RuntimeError("VirusTotal API key not configured.")
    api = "https://www.virustotal.com/vtapi/v2/url/report"
    r = requests.get(api, params={"apikey": VT_API_KEY, "resource": url}, timeout=20)
    r.raise_for_status()
    return r.json()


def check_url(url):
    try:
        data = vt_check_url(url)
        is_mal = data.get("positives", 0) > 0 if data.get("response_code") == 1 else False
        return is_mal, data
    except Exception as e:
        log_action(f"Error checking {url}: {e}")
        return False, {"error": str(e)}


def block_urls(urls: List[str]) -> Tuple[int, int]:
    path = get_hosts_path()
    blocked, already = 0, 0
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        existing = f.readlines()
    with open(path, "a", encoding="utf-8") as f:
        for u in urls:
            if any(u in line for line in existing):
                already += 1
            else:
                f.write(f"127.0.0.1 {u}\n")
                blocked += 1
                log_action(f"Blocked {u}")
    return blocked, already


def unblock_urls(urls: List[str]) -> Tuple[int, int]:
    path = get_hosts_path()
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    new_lines, removed = [], 0
    for line in lines:
        if any(u in line for u in urls):
            removed += 1
        else:
            new_lines.append(line)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    for u in urls:
        log_action(f"Unblocked {u}")
    return removed, len(urls) - removed
