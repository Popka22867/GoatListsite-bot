import base64
import datetime
import json
import os
import re
import secrets
import string
import threading
import time
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# ========================================================================
# ⚙️ КОНФИГУРАЦИЯ, ТОКЕНЫ И ССЫЛКИ (В САМОМ ВЕРХУ)
# ========================================================================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9186799921:AAEmMfPNQfoKJ-95n9OIuo7ZqL6ociG8DAo")
REGISTER_BOT_USERNAME = os.environ.get("REGISTER_BOT_USERNAME", "registergoat_bot")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "6795794125"))

CHANNEL_ID = os.environ.get("CHANNEL_ID", "@sojfhowornbcj7282")
STORAGE_CHANNEL_ID = os.environ.get("STORAGE_CHANNEL_ID", CHANNEL_ID)
ADMIN_DB_CHANNEL_ID = os.environ.get("ADMIN_DB_CHANNEL_ID", CHANNEL_ID)

SITE_URL = os.environ.get("SITE_URL", "https://goatlistsite.onrender.com")
CHANNEL_LINK = os.environ.get("CHANNEL_LINK", "https://t.me/goat1488_67")

ONLINE_TTL_SECONDS = 75
POLL_TIMEOUT_SECONDS = 25
CONFLICT_RETRY_DELAY = 8
ERROR_RETRY_DELAY = 3

PIN_DISABLE_NOTIFICATION = True
PIN_CAPTION_TEMPLATE = (
    "📦 <b>GoatList Admin DB</b>\n"
    "Обновлено: <code>{updated_at}</code>\n"
    "Пользователей: <b>{users_count}</b> | Постов: <b>{posts_count}</b> | Онлайн: <b>{online_now}</b>"
)

TRACKED_DB_FILENAMES = {
    "data.json",
    "goatfiles.db",
    "database_users.txt",
    "database_app.txt",
}
# ========================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_DB_FILE = os.path.join(BASE_DIR, "data.json")
GOATFILES_DB_FILE = os.path.join(BASE_DIR, "goatfiles.db")
USERS_TXT_FILE = os.path.join(BASE_DIR, "database_users.txt")
DATABASE_TXT_FILE = os.path.join(BASE_DIR, "database_app.txt")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
CHANNEL_MEDIA_CACHE_DIR = os.path.join(BASE_DIR, "tg_media_cache")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(CHANNEL_MEDIA_CACHE_DIR, exist_ok=True)

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
TG_FILE_API = f"https://api.telegram.org/file/bot{BOT_TOKEN}"

app = Flask(__name__)
CORS(app)

db_lock = threading.Lock()
pin_push_lock = threading.Lock()
pin_pull_lock = threading.Lock()
media_fetch_lock = threading.Lock()
last_pin_push_ts = 0.0
last_pin_pull_ts = 0.0

_BOT_POLLING_STARTED = False
_BOT_POLLING_LOCK = threading.Lock()

META_LINE_RE = re.compile(
    r"^\s*(?:название|платформа\s*/\s*версия|платформа|версия|теги|функции|more\s*information|ссылка)\s*:",
    re.IGNORECASE,
)


def now_str() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def parse_ts(ts_str: str) -> float:
    try:
        return datetime.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception:
        return 0.0


def clean_description(text: str) -> str:
    if not text:
        return ""
    no_links = re.sub(r"https?://\S+|t\.me/\S+", "", str(text))
    cleaned_lines: list[str] = []

    for raw_line in no_links.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^\s*описание\s*:", line, re.IGNORECASE):
            val = re.sub(r"^\s*описание\s*:\s*", "", line, flags=re.IGNORECASE).strip()
            if val and val != "—":
                cleaned_lines.append(val)
            continue
        if META_LINE_RE.match(line):
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def get_item_msg_ids(item: dict) -> list[int]:
    if not isinstance(item, dict):
        return []
    mids = item.get("msg_ids")
    if isinstance(mids, list) and mids:
        out = []
        for m in mids:
            try:
                out.append(int(m))
            except (TypeError, ValueError):
                pass
        if out:
            return out
    single = item.get("msg_id") or item.get("channel_message_id")
    if single is not None:
        try:
            return [int(single)]
        except (TypeError, ValueError):
            pass
    return []


def build_channel_post_link(channel_id: str | int, message_id: int | None) -> str:
    if not message_id:
        return "—"
    ch = str(channel_id).strip()
    if ch.startswith("@"):
        return f"https://t.me/{ch.lstrip('@')}/{message_id}"
    if ch.startswith("-100"):
        return f"https://t.me/c/{ch[4:]}/{message_id}"
    return f"message_id:{message_id}"


def build_register_bot_url(code: str = "") -> str:
    bot_user = (REGISTER_BOT_USERNAME or "registergoat_bot").strip().lstrip("@")
    if code:
        return f"https://t.me/{bot_user}?start={code}"
    return f"https://t.me/{bot_user}"


def format_user_mention(user_obj: dict) -> str:
    uid = user_obj.get("id")
    raw_uname = str(user_obj.get("username") or "").strip()
    has_uname = bool(raw_uname and raw_uname != "-" and raw_uname.lower() != "none")
    uname_clean = raw_uname.lstrip("@") if has_uname else ""
    label = f"@{uname_clean}" if has_uname else f"ID {uid}"
    return f"<a href='tg://user?id={uid}'>{label}</a> (<code>{uid}</code>)"


def get_client_ip(req) -> str:
    forwarded = req.headers.get("X-Forwarded-For", "")
    if forwarded:
        first_ip = forwarded.split(",")[0].strip()
        if first_ip:
            return first_ip
    real_ip = (req.headers.get("X-Real-IP") or "").strip()
    if real_ip:
        return real_ip
    return (req.remote_addr or "unknown").strip()


def record_user_ip(user_obj: dict, ip_addr: str) -> None:
    if not ip_addr:
        ip_addr = "unknown"
    ips = user_obj.setdefault("ips", [])
    if ip_addr not in ips:
        ips.append(ip_addr)
    user_obj["last_ip"] = ip_addr


def ensure_user_defaults(user_obj: dict) -> dict:
    user_obj.setdefault("miner_enabled", False)
    user_obj.setdefault("downloads_count", 0)
    user_obj.setdefault("downloaded_files", {})
    user_obj.setdefault("ips", [])
    return user_obj


def default_data() -> dict:
    return {
        "sessions": {},
        "users": {},
        "ip_index": {},
        "active_visitors": {},
        "online_stats": {
            "max_online": 0,
            "max_online_at": "",
        },
        "items": [],
    }


def normalize_db_dict(raw: dict) -> dict:
    data = dict(raw) if isinstance(raw, dict) else {}
    data.setdefault("sessions", {})
    data.setdefault("users", {})
    for u in data["users"].values():
        if isinstance(u, dict):
            ensure_user_defaults(u)
    data.setdefault("ip_index", {})
    data.setdefault("active_visitors", {})
    data.setdefault("online_stats", {"max_online": 0, "max_online_at": ""})
    if "items" not in data and isinstance(data.get("posts"), list):
        data["items"] = data["posts"]
    data.setdefault("items", [])

    for it in data["items"]:
        if isinstance(it, dict):
            existing_short = (it.get("short_info") or "").strip()
            existing_desc = (it.get("desc") or "").strip()
            best_desc = existing_short or existing_desc
            if best_desc:
                cleaned = clean_description(best_desc)
                if cleaned:
                    it["short_info"] = cleaned
                    it["desc"] = cleaned

    return data


def has_meaningful_data(data: dict) -> bool:
    if not isinstance(data, dict):
        return False
    return bool(data.get("items")) or bool(data.get("users")) or bool(data.get("sessions"))


def merge_db_records(base: dict, incoming: dict) -> dict:
    merged = normalize_db_dict(base)
    inc = normalize_db_dict(incoming)

    # Пользователи: объединяем по ID, сохраняя актуальные статусы и счётчики
    for uid_str, inc_user in (inc.get("users") or {}).items():
        if not isinstance(inc_user, dict):
            continue
        inc_clean = ensure_user_defaults(dict(inc_user))
        if uid_str not in merged["users"]:
            merged["users"][uid_str] = inc_clean
        else:
            cur_u = ensure_user_defaults(merged["users"][uid_str])
            for k, v in inc_clean.items():
                if k == "ips":
                    for ip_item in v:
                        if ip_item and ip_item not in cur_u["ips"]:
                            cur_u["ips"].append(ip_item)
                elif k == "downloaded_files" and isinstance(v, dict):
                    dl_map = cur_u.setdefault("downloaded_files", {})
                    for fname, cnt in v.items():
                        dl_map[fname] = max(int(dl_map.get(fname, 0)), int(cnt or 0))
                elif k == "downloads_count":
                    cur_u["downloads_count"] = max(int(cur_u.get("downloads_count", 0)), int(v or 0))
                elif k == "miner_enabled":
                    cur_u["miner_enabled"] = bool(v)
                elif v not in (None, "", []):
                    cur_u[k] = v

    # Индекс IP
    for ip_k, uid_list in (inc.get("ip_index") or {}).items():
        bucket = merged["ip_index"].setdefault(ip_k, [])
        if isinstance(uid_list, list):
            for u_val in uid_list:
                if u_val not in bucket:
                    bucket.append(u_val)

    # Посты / элементы каталога: дедупликация по id
    existing_by_id = {
        str(it.get("id")): idx
        for idx, it in enumerate(merged["items"])
        if isinstance(it, dict) and it.get("id")
    }
    for inc_item in inc.get("items") or []:
        if not isinstance(inc_item, dict):
            continue
        item_id = str(inc_item.get("id") or "").strip()
        if item_id and item_id in existing_by_id:
            idx = existing_by_id[item_id]
            cur_item = merged["items"][idx]
            for k, v in inc_item.items():
                if k == "downloads_count":
                    cur_item["downloads_count"] = max(int(cur_item.get("downloads_count", 0)), int(v or 0))
                elif v not in (None, "", []):
                    cur_item[k] = v
        else:
            merged["items"].append(dict(inc_item))
            if item_id:
                existing_by_id[item_id] = len(merged["items"]) - 1

    # Сессии
    for s_code, s_val in (inc.get("sessions") or {}).items():
        if s_code not in merged["sessions"] and isinstance(s_val, dict):
            merged["sessions"][s_code] = dict(s_val)

    # Онлайн статистика
    inc_stats = inc.get("online_stats") or {}
    cur_stats = merged.setdefault("online_stats", {"max_online": 0, "max_online_at": ""})
    if int(inc_stats.get("max_online", 0)) > int(cur_stats.get("max_online", 0)):
        cur_stats["max_online"] = int(inc_stats["max_online"])
        cur_stats["max_online_at"] = str(inc_stats.get("max_online_at") or cur_stats.get("max_online_at") or "")

    return normalize_db_dict(merged)


def prune_and_get_online(db: dict) -> tuple[int, int, str]:
    now_ts = time.time()
    visitors = db.setdefault("active_visitors", {})
    alive = {
        k: v
        for k, v in visitors.items()
        if (now_ts - float(v.get("last_ping", 0))) <= ONLINE_TTL_SECONDS
    }
    db["active_visitors"] = alive
    current_online = len(alive)

    o_stats = db.setdefault("online_stats", {"max_online": 0, "max_online_at": ""})
    max_online = int(o_stats.get("max_online", 0))
    max_at = str(o_stats.get("max_online_at") or "")
    if current_online > max_online:
        max_online = current_online
        max_at = now_str()
        o_stats["max_online"] = max_online
        o_stats["max_online_at"] = max_at

    return current_online, max_online, max_at


def write_users_txt(data: dict) -> None:
    lines = [
        "=== GOATLIST DATABASE USERS ===",
        f"Updated: {now_str()}",
        "",
    ]
    users = list(data.get("users", {}).values())
    if not users:
        lines.append("Пользователей пока нет.")
    else:
        for idx, u in enumerate(users, start=1):
            uid = u.get("id")
            name = u.get("name", "User")
            uname = u.get("username", "-")
            miner_st = "ON" if u.get("miner_enabled") else "OFF"
            reg = u.get("reg_time", "-")
            seen = u.get("last_seen", reg)
            last_ip = u.get("last_ip", "unknown")
            all_ips = ", ".join(u.get("ips", [])) or last_ip
            dl_cnt = int(u.get("downloads_count", 0))
            dl_files = u.get("downloaded_files") or {}
            files_txt = ", ".join(f"{k} (x{v})" for k, v in dl_files.items()) if dl_files else "нет"
            lines.append(
                f"{idx}. ID: {uid} | Link: tg://user?id={uid} | Name: {name} | Username: {uname} | "
                f"Miner: {miner_st} | Registered: {reg} | LastSeen: {seen} | IP: {last_ip} | "
                f"AllIPs: [{all_ips}] | Downloads: {dl_cnt} | Files: {files_txt}"
            )

    tmp_path = USERS_TXT_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp_path, USERS_TXT_FILE)


def write_goatfiles_db_file(data: dict) -> None:
    payload = {
        "updated_at": now_str(),
        "users": data.get("users", {}),
        "posts": data.get("items", []),
        "ip_index": data.get("ip_index", {}),
        "online_stats": data.get("online_stats", {"max_online": 0, "max_online_at": ""}),
    }
    tmp_path = GOATFILES_DB_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, GOATFILES_DB_FILE)


def write_database_app_txt(data: dict) -> None:
    cur_online, max_online, max_at = prune_and_get_online(data)
    users = list(data.get("users", {}).values())
    posts = data.get("items", [])

    lines = [
        "==========================================",
        "            GOATLIST DATABASE APP         ",
        f"Updated: {now_str()}",
        "==========================================",
        "",
        "[TAB: USERS]",
        f"Total users: {len(users)}",
    ]

    if not users:
        lines.append("  (empty)")
    else:
        for idx, u in enumerate(users, start=1):
            uid = u.get("id")
            name = u.get("name", "User")
            uname = u.get("username", "-")
            miner_st = "ON" if u.get("miner_enabled") else "OFF"
            reg = u.get("reg_time", "-")
            seen = u.get("last_seen", reg)
            last_ip = u.get("last_ip", "unknown")
            all_ips = ", ".join(u.get("ips", [])) or last_ip
            dl_cnt = int(u.get("downloads_count", 0))
            dl_files = u.get("downloaded_files") or {}
            files_txt = ", ".join(f"{k} (x{v})" for k, v in dl_files.items()) if dl_files else "none"
            lines.append(
                f"  {idx}. Name: {name} | Username: {uname} | ID: {uid} | Link: tg://user?id={uid} | "
                f"Miner: {miner_st} | IP: {last_ip} (all: {all_ips}) | Reg: {reg} | Seen: {seen} | "
                f"Downloads: {dl_cnt} | Files: {files_txt}"
            )

    lines.extend([
        "",
        "[TAB: POSTS]",
        f"Total posts: {len(posts)}",
    ])

    if not posts:
        lines.append("  (empty)")
    else:
        for idx, p in enumerate(posts, start=1):
            title = p.get("name", "Untitled")
            platform = p.get("platform", "-")
            version = p.get("version", "-")
            mids = get_item_msg_ids(p)
            msg_id = mids[0] if mids else p.get("channel_message_id")
            target_ch = p.get("channel_target") or CHANNEL_ID
            post_link = p.get("channel_post_link") or build_channel_post_link(target_ch, msg_id)
            dl_url = p.get("download_url", "-")
            dl_count = int(p.get("downloads_count", 0))
            desc = (p.get("short_info") or p.get("desc") or "").replace("\n", " ")
            tags = ", ".join(f"#{str(t).lstrip('#')}" for t in (p.get("search_tags") or [])) or "-"
            lines.append(
                f"  {idx}. Название: {title} | OS: {platform} ({version}) | "
                f"Message: {msg_id or '-'} | Ссылка на пост: {post_link} | "
                f"Описание: {desc or '-'} | Файл: {dl_url} | Скачиваний: {dl_count} | Теги: {tags}"
            )

    lines.extend([
        "",
        "[TAB: STATS]",
        f"  Current online: {cur_online}",
        f"  Max online: {max_online} (at: {max_at or '-'})",
        f"  Unique IPs: {len(data.get('ip_index', {}))}",
        f"  Total downloads: {sum(int(u.get('downloads_count', 0)) for u in users)}",
        "",
    ])

    tmp_path = DATABASE_TXT_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.replace(tmp_path, DATABASE_TXT_FILE)


def write_all_derived_files(data: dict) -> None:
    write_goatfiles_db_file(data)
    write_users_txt(data)
    write_database_app_txt(data)


def load_db() -> dict:
    if not os.path.exists(JSON_DB_FILE):
        return default_data()
    try:
        with open(JSON_DB_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            raise ValueError("Invalid JSON root")
        return normalize_db_dict(raw)
    except Exception:
        return default_data()


def save_db(data: dict, push_pin: bool = True, force_pin: bool = False, write_derived: bool = True) -> None:
    normalized = normalize_db_dict(data)
    if not has_meaningful_data(normalized):
        print("[DB] Skip saving empty database", flush=True)
        return

    tmp_path = JSON_DB_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, JSON_DB_FILE)

    if write_derived:
        try:
            write_all_derived_files(normalized)
        except Exception:
            pass

    if push_pin:
        try:
            sync_and_pin_database_txt(normalized, force=force_pin)
        except Exception:
            pass


def tg_api(method: str, payload: dict | None = None) -> dict:
    try:
        r = requests.post(f"{TG_API}/{method}", json=payload or {}, timeout=20)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}


def download_tg_file_bytes(file_id: str) -> bytes | None:
    info = tg_api("getFile", {"file_id": file_id})
    if not info.get("ok"):
        return None
    file_path = ((info.get("result") or {}).get("file_path") or "").strip()
    if not file_path:
        return None
    try:
        r = requests.get(f"{TG_FILE_API}/{file_path}", timeout=25)
        if r.status_code == 200:
            return r.content
    except Exception:
        pass
    return None


# ================= МОМЕНТАЛЬНАЯ ПОДТЯЖКА ФАЙЛОВ ИЗ ЗАКРЕПА =================

def extract_document_from_tg_message(msg_obj: dict) -> tuple[str, str] | None:
    if not isinstance(msg_obj, dict):
        return None
    doc = msg_obj.get("document") or {}
    fname = os.path.basename((doc.get("file_name") or "").strip())
    fid = (doc.get("file_id") or "").strip()
    if fname in TRACKED_DB_FILENAMES and fid:
        return fname, fid
    return None


def pull_all_files_from_pinned_message(force: bool = False) -> dict:
    """
    Мгновенно проверяет закреплённое сообщение канала и соседние сообщения рядом с ним,
    скачивает все найденные файлы БД (data.json, goatfiles.db, database_users.txt, database_app.txt)
    и объединяет данные в актуальную базу.
    """
    global last_pin_pull_ts

    target_chat = ADMIN_DB_CHANNEL_ID or CHANNEL_ID
    if not target_chat or not ADMIN_ID:
        return {"ok": False, "fetched": [], "merged_db": False, "pinned_id": None}

    now_ts = time.time()
    with pin_pull_lock:
        if not force and (now_ts - last_pin_pull_ts) < 2.0:
            return {"ok": True, "fetched": [], "merged_db": False, "pinned_id": None, "cached": True}

        chat_info = tg_api("getChat", {"chat_id": target_chat})
        if not chat_info.get("ok"):
            return {"ok": False, "fetched": [], "merged_db": False, "pinned_id": None}

        pinned = (chat_info.get("result") or {}).get("pinned_message") or {}
        pinned_id = pinned.get("message_id")
        if not pinned_id:
            return {"ok": True, "fetched": [], "merged_db": False, "pinned_id": None}

        pinned_int = int(pinned_id)
        found_docs: dict[str, str] = {}

        # Сначала проверяем само закреплённое сообщение
        direct_doc = extract_document_from_tg_message(pinned)
        if direct_doc:
            found_docs[direct_doc[0]] = direct_doc[1]

        # Затем проходим по сообщениям вокруг закрепа (альбомы/пачка файлов в закрепе)
        candidate_ids: list[int] = [pinned_int]
        for delta in range(1, 12):
            candidate_ids.append(pinned_int - delta)
            candidate_ids.append(pinned_int + delta)

        for msg_id in candidate_ids:
            if msg_id < 1 or len(found_docs) >= len(TRACKED_DB_FILENAMES):
                continue
            fwd = tg_api("forwardMessage", {
                "chat_id": ADMIN_ID,
                "from_chat_id": target_chat,
                "message_id": msg_id,
            })
            if not fwd.get("ok"):
                continue
            msg_obj = fwd.get("result") or {}
            copied_id = msg_obj.get("message_id")
            if copied_id:
                tg_api("deleteMessage", {"chat_id": ADMIN_ID, "message_id": copied_id})

            doc_pair = extract_document_from_tg_message(msg_obj)
            if doc_pair and doc_pair[0] not in found_docs:
                found_docs[doc_pair[0]] = doc_pair[1]

        last_pin_pull_ts = time.time()

        fetched_files: list[str] = []
        downloaded_blobs: dict[str, bytes] = {}
        for fname, fid in found_docs.items():
            blob = download_tg_file_bytes(fid)
            if blob:
                downloaded_blobs[fname] = blob
                fetched_files.append(fname)

        if not downloaded_blobs:
            return {"ok": True, "fetched": [], "merged_db": False, "pinned_id": pinned_int}

        local_db = load_db()
        combined_db = normalize_db_dict(local_db)
        merged_any = False

        if "data.json" in downloaded_blobs:
            try:
                parsed_json = json.loads(downloaded_blobs["data.json"].decode("utf-8"))
                norm_json = normalize_db_dict(parsed_json)
                if has_meaningful_data(norm_json):
                    combined_db = merge_db_records(combined_db, norm_json)
                    merged_any = True
            except Exception:
                pass

        if "goatfiles.db" in downloaded_blobs:
            try:
                parsed_db = json.loads(downloaded_blobs["goatfiles.db"].decode("utf-8"))
                if isinstance(parsed_db, dict):
                    norm_from_db = normalize_db_dict({
                        "sessions": {},
                        "users": parsed_db.get("users") or {},
                        "ip_index": parsed_db.get("ip_index") or {},
                        "active_visitors": {},
                        "online_stats": parsed_db.get("online_stats") or {"max_online": 0, "max_online_at": ""},
                        "items": parsed_db.get("posts") or parsed_db.get("items") or [],
                    })
                    if has_meaningful_data(norm_from_db):
                        combined_db = merge_db_records(combined_db, norm_from_db)
                        merged_any = True
            except Exception:
                pass

        # Сохраняем все скачанные файлы локально
        file_targets = {
            "data.json": JSON_DB_FILE,
            "goatfiles.db": GOATFILES_DB_FILE,
            "database_users.txt": USERS_TXT_FILE,
            "database_app.txt": DATABASE_TXT_FILE,
        }
        for fname, blob in downloaded_blobs.items():
            target_path = file_targets.get(fname)
            if target_path:
                tmp_p = target_path + ".tmp"
                with open(tmp_p, "wb") as f:
                    f.write(blob)
                os.replace(tmp_p, target_path)

        if merged_any and has_meaningful_data(combined_db):
            save_db(combined_db, push_pin=False, write_derived=True)
            print(f"[PIN-PULL] Instant sync from pinned #{pinned_int}: {fetched_files}", flush=True)

        return {
            "ok": True,
            "fetched": fetched_files,
            "merged_db": merged_any,
            "pinned_id": pinned_int,
        }


def restore_db_from_channel_if_needed() -> bool:
    res = pull_all_files_from_pinned_message(force=True)
    return bool(res.get("merged_db"))


# ================= ИКОНКИ / МЕДИА ИЗ TELEGRAM =================

def extract_tg_icon_file_id(msg_obj: dict) -> tuple[str, str]:
    if not isinstance(msg_obj, dict):
        return "", "image/jpeg"

    photos = msg_obj.get("photo")
    if isinstance(photos, list) and photos:
        best = photos[-1]
        fid = (best.get("file_id") or "").strip()
        if fid:
            return fid, "image/jpeg"

    anim = msg_obj.get("animation") or {}
    if anim.get("file_id"):
        return str(anim["file_id"]).strip(), (anim.get("mime_type") or "image/gif")

    sticker = msg_obj.get("sticker") or {}
    if sticker.get("file_id"):
        if sticker.get("is_animated") or sticker.get("is_video"):
            thumb = sticker.get("thumbnail") or {}
            if thumb.get("file_id"):
                return str(thumb["file_id"]).strip(), "image/webp"
        return str(sticker["file_id"]).strip(), "image/webp"

    doc = msg_obj.get("document") or {}
    mime = (doc.get("mime_type") or "").lower()
    if doc.get("file_id") and mime.startswith("image/"):
        return str(doc["file_id"]).strip(), mime

    thumb = doc.get("thumbnail") or {}
    if thumb.get("file_id"):
        return str(thumb["file_id"]).strip(), "image/jpeg"

    video = msg_obj.get("video") or {}
    v_thumb = video.get("thumbnail") or {}
    if v_thumb.get("file_id"):
        return str(v_thumb["file_id"]).strip(), "image/jpeg"

    return "", "image/jpeg"


def mime_to_ext(mime_type: str) -> str:
    m = (mime_type or "").lower()
    if "png" in m:
        return "png"
    if "webp" in m:
        return "webp"
    if "gif" in m:
        return "gif"
    if "mp4" in m:
        return "mp4"
    return "jpg"


def find_cached_icon(msg_id: int) -> tuple[str, str] | None:
    prefix = f"msg_{msg_id}."
    for fname in os.listdir(CHANNEL_MEDIA_CACHE_DIR):
        if fname.startswith(prefix):
            ext = fname.rsplit(".", 1)[-1].lower()
            mime = "image/jpeg"
            if ext == "png":
                mime = "image/png"
            elif ext == "webp":
                mime = "image/webp"
            elif ext == "gif":
                mime = "image/gif"
            elif ext == "mp4":
                mime = "video/mp4"
            return fname, mime
    return None


def fetch_and_save_icon_from_channel(msg_id: int) -> tuple[str, str] | None:
    cached = find_cached_icon(msg_id)
    if cached:
        return cached

    with media_fetch_lock:
        cached = find_cached_icon(msg_id)
        if cached:
            return cached

        channels_to_try = []
        for ch in (CHANNEL_ID, STORAGE_CHANNEL_ID):
            if ch and ch not in channels_to_try:
                channels_to_try.append(ch)

        if not channels_to_try or not ADMIN_ID:
            return None

        for target_chat in channels_to_try:
            fwd = tg_api("forwardMessage", {
                "chat_id": ADMIN_ID,
                "from_chat_id": target_chat,
                "message_id": int(msg_id),
            })
            if not fwd.get("ok"):
                continue

            msg_obj = fwd.get("result") or {}
            copied_id = msg_obj.get("message_id")
            if copied_id:
                tg_api("deleteMessage", {"chat_id": ADMIN_ID, "message_id": copied_id})

            file_id, mime_type = extract_tg_icon_file_id(msg_obj)
            if not file_id:
                continue

            raw_bytes = download_tg_file_bytes(file_id)
            if not raw_bytes:
                continue

            ext = mime_to_ext(mime_type)
            cache_name = f"msg_{msg_id}.{ext}"
            cache_path = os.path.join(CHANNEL_MEDIA_CACHE_DIR, cache_name)
            with open(cache_path, "wb") as f:
                f.write(raw_bytes)

            upload_path = os.path.join(UPLOADS_DIR, cache_name)
            try:
                with open(upload_path, "wb") as uf:
                    uf.write(raw_bytes)
            except Exception:
                pass

            return cache_name, mime_type

    return None


def resolve_item_icon_url(item: dict) -> str:
    media_url = (item.get("media_url") or "").strip()
    mids = get_item_msg_ids(item)

    if "/uploads/" in media_url:
        fname = os.path.basename(media_url.split("/uploads/", 1)[1].split("?", 1)[0])
        if fname and os.path.isfile(os.path.join(UPLOADS_DIR, fname)):
            return media_url
        if mids:
            return f"/api/channel-media/{mids[0]}"

    if not media_url and mids:
        return f"/api/channel-media/{mids[0]}"

    return media_url


# ================= СИНХРОНИЗАЦИЯ И ЗАКРЕП БАЗЫ =================

def send_single_doc_to_channel(chat_id: str | int, filepath: str, download_name: str, caption: str = "") -> int | None:
    if not os.path.isfile(filepath):
        return None
    try:
        with open(filepath, "rb") as f:
            resp = requests.post(
                f"{TG_API}/sendDocument",
                data={
                    "chat_id": chat_id,
                    "caption": caption,
                    "parse_mode": "HTML",
                    "disable_notification": PIN_DISABLE_NOTIFICATION,
                },
                files={"document": (download_name, f, "application/octet-stream")},
                timeout=30,
            ).json()
        return ((resp or {}).get("result") or {}).get("message_id")
    except Exception:
        return None


def sync_and_pin_database_txt(data: dict, force: bool = False) -> None:
    global last_pin_push_ts
    normalized = normalize_db_dict(data)
    if not has_meaningful_data(normalized):
        print("[DB] Skip pushing empty database to channel", flush=True)
        return

    write_all_derived_files(normalized)

    target_chat = ADMIN_DB_CHANNEL_ID or CHANNEL_ID
    if not target_chat:
        return

    now_ts = time.time()
    with pin_push_lock:
        if not force and (now_ts - last_pin_push_ts) < 3.0:
            return
        last_pin_push_ts = now_ts

    cur_online, _, _ = prune_and_get_online(normalized)
    caption = PIN_CAPTION_TEMPLATE.format(
        updated_at=now_str(),
        users_count=len(normalized.get("users", {})),
        posts_count=len(normalized.get("items", [])),
        online_now=cur_online,
    )

    send_single_doc_to_channel(target_chat, USERS_TXT_FILE, "database_users.txt", "👥 <code>database_users.txt</code>")
    send_single_doc_to_channel(target_chat, GOATFILES_DB_FILE, "goatfiles.db", "🗄 <code>goatfiles.db</code>")
    send_single_doc_to_channel(target_chat, JSON_DB_FILE, "data.json", "📄 <code>data.json</code>")
    main_msg_id = send_single_doc_to_channel(target_chat, DATABASE_TXT_FILE, "database_app.txt", caption)

    if main_msg_id:
        tg_api("pinChatMessage", {
            "chat_id": target_chat,
            "message_id": main_msg_id,
            "disable_notification": PIN_DISABLE_NOTIFICATION,
        })


def send_storage_to_channel(
    kind: str,
    caption: str,
    *,
    file_id: str | None = None,
    file_url: str | None = None,
    local_path: str | None = None,
    channel_id: str | int = STORAGE_CHANNEL_ID,
) -> int | None:
    kind = (kind or "photo").lower()
    method_map = {
        "photo": ("sendPhoto", "photo"),
        "document": ("sendDocument", "document"),
        "video": ("sendVideo", "video"),
        "animation": ("sendAnimation", "animation"),
    }

    if kind == "text":
        res = tg_api("sendMessage", {
            "chat_id": channel_id,
            "text": caption or "—",
            "parse_mode": "HTML",
        })
        return ((res or {}).get("result") or {}).get("message_id")

    method, field = method_map.get(kind, ("sendPhoto", "photo"))

    if local_path and os.path.isfile(local_path):
        try:
            with open(local_path, "rb") as f:
                r = requests.post(
                    f"{TG_API}/{method}",
                    data={"chat_id": channel_id, "caption": caption, "parse_mode": "HTML"},
                    files={field: f},
                    timeout=30,
                )
            res = r.json()
            if res.get("ok"):
                return ((res.get("result") or {}).get("message_id"))
        except Exception:
            pass

    val = (file_id or file_url or "").strip()
    if val:
        res = tg_api(method, {
            "chat_id": channel_id,
            field: val,
            "caption": caption,
            "parse_mode": "HTML",
        })
        if res.get("ok"):
            return ((res.get("result") or {}).get("message_id"))

    fallback = tg_api("sendMessage", {
        "chat_id": channel_id,
        "text": caption or "—",
        "parse_mode": "HTML",
    })
    return ((fallback or {}).get("result") or {}).get("message_id")


def gen_captcha_8() -> str:
    letters = string.ascii_uppercase
    digits = string.digits
    pool = letters + digits
    chars = [
        secrets.choice(letters),
        secrets.choice(letters),
        secrets.choice(letters),
        secrets.choice(digits),
        secrets.choice(digits),
        secrets.choice(pool),
        secrets.choice(pool),
        secrets.choice(pool),
    ]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def save_uploaded_media(data_url: str, media_type: str) -> tuple[str, str | None]:
    if not data_url:
        return "", None

    if data_url.startswith("data:") and "," in data_url:
        header, b64_part = data_url.split(",", 1)
        ext = "png"
        if "image/jpeg" in header or "image/jpg" in header:
            ext = "jpg"
        elif "image/webp" in header:
            ext = "webp"
        elif "image/gif" in header:
            ext = "gif"
        elif "video/mp4" in header or media_type == "video":
            ext = "mp4"
        elif "video/webm" in header:
            ext = "webm"

        filename = f"{secrets.token_hex(8)}.{ext}"
        filepath = os.path.join(UPLOADS_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(base64.b64decode(b64_part))

        base = SITE_URL.rstrip("/") if SITE_URL.startswith("http") else request.host_url.rstrip("/")
        return f"{base}/uploads/{filename}", filepath

    if "/uploads/" in data_url:
        fname = os.path.basename(data_url.split("/uploads/", 1)[1].split("?", 1)[0])
        fpath = os.path.join(UPLOADS_DIR, fname)
        return data_url, (fpath if os.path.isfile(fpath) else None)

    return data_url, None


def format_channel_caption(item: dict) -> str:
    tags = item.get("search_tags") or []
    tags_formatted = ", ".join(f"#{str(t).lstrip('#')}" for t in tags) if tags else "—"
    funcs = item.get("functions") or []
    funcs_formatted = ", ".join(funcs) if funcs else "—"
    desc = clean_description(item.get("short_info") or item.get("desc") or "") or "—"
    more = item.get("more_info") or "—"
    link = item.get("download_url") or "—"
    platform = item.get("platform") or "—"
    version = item.get("version") or "—"

    return (
        f"<b>Название:</b> {item.get('name', '—')}\n"
        f"<b>Платформа / Версия:</b> {platform} ({version})\n"
        f"<b>Описание:</b> {desc}\n"
        f"<b>Теги:</b> {tags_formatted}\n"
        f"<b>Функции:</b> {funcs_formatted}\n"
        f"<b>More information:</b> {more}\n"
        f"<b>Ссылка:</b> {link}"
    )


def publish_item_to_channel(item: dict, local_filepath: str | None) -> tuple[int | None, str]:
    caption = format_channel_caption(item)
    media_type = (item.get("media_type") or "image").lower()
    media_url = (item.get("media_url") or "").strip()

    kind = "photo"
    if media_type == "video":
        kind = "video"
    elif media_type == "gif":
        kind = "animation"
    elif not local_filepath and not (media_url.startswith("http://") or media_url.startswith("https://")):
        kind = "text"

    msg_id = send_storage_to_channel(
        kind,
        caption,
        file_url=media_url if (media_url.startswith("http://") or media_url.startswith("https://")) else None,
        local_path=local_filepath,
        channel_id=CHANNEL_ID,
    )
    post_link = build_channel_post_link(CHANNEL_ID, msg_id)
    return msg_id, post_link


# ================= СТАТИКА / МЕДИА =================

@app.route("/")
@app.route("/index.html")
def serve_index():
    index_path = os.path.join(BASE_DIR, "index.html")
    if os.path.isfile(index_path):
        return send_from_directory(BASE_DIR, "index.html")
    return "GoatList server is live (index.html not found).", 200


@app.route("/health")
def serve_health():
    return jsonify({"ok": True, "status": "live"}), 200


@app.route("/api/channel-media/<int:msg_id>")
def serve_channel_media(msg_id: int):
    result = fetch_and_save_icon_from_channel(msg_id)
    if not result:
        return jsonify({"ok": False, "error": "Icon not found in channel"}), 404
    cache_name, mime_type = result
    return send_from_directory(CHANNEL_MEDIA_CACHE_DIR, cache_name, mimetype=mime_type)


@app.route("/<path:filename>")
def serve_root_file(filename: str):
    target = os.path.join(BASE_DIR, filename)
    if os.path.isfile(target):
        return send_from_directory(BASE_DIR, filename)
    return jsonify({"ok": False, "error": "Not found"}), 404


@app.route("/uploads/<path:filename>")
def serve_upload(filename: str):
    upload_path = os.path.join(UPLOADS_DIR, filename)
    if os.path.isfile(upload_path):
        return send_from_directory(UPLOADS_DIR, filename)

    match = re.match(r"^msg_(\d+)\.[a-zA-Z0-9]+$", filename)
    if match:
        msg_id = int(match.group(1))
        result = fetch_and_save_icon_from_channel(msg_id)
        if result:
            cache_name, mime_type = result
            return send_from_directory(CHANNEL_MEDIA_CACHE_DIR, cache_name, mimetype=mime_type)

    return jsonify({"ok": False, "error": "Not found"}), 404


# ================= API =================

@app.route("/api/presence/ping", methods=["POST"])
def api_presence_ping():
    body = request.get_json(silent=True) or {}
    visitor_id = (body.get("visitor_id") or "").strip() or f"ip_{get_client_ip(request)}"
    tg_id = body.get("tg_id")
    client_ip = get_client_ip(request)
    now_ts = time.time()

    with db_lock:
        db = load_db()
        prev_max = int((db.get("online_stats") or {}).get("max_online", 0))
        db.setdefault("active_visitors", {})[visitor_id] = {
            "last_ping": now_ts,
            "tg_id": tg_id,
            "ip": client_ip,
        }
        cur_online, max_online, max_at = prune_and_get_online(db)
        if max_online > prev_max and has_meaningful_data(db):
            save_db(db, push_pin=True, write_derived=True)

    return jsonify({
        "ok": True,
        "current_online": cur_online,
        "max_online": max_online,
        "max_online_at": max_at,
    })


@app.route("/api/miner/status", methods=["GET", "POST"])
def api_miner_status():
    body = request.get_json(silent=True) or {}
    raw_uid = body.get("tg_id") if body.get("tg_id") is not None else request.args.get("tg_id")
    uid_str = str(raw_uid or "").strip()
    if not uid_str:
        return jsonify({"ok": False, "error": "missing tg_id"}), 400

    with db_lock:
        db = load_db()
        user = db.get("users", {}).get(uid_str)
        if not user and not has_meaningful_data(db):
            pull_all_files_from_pinned_message(force=False)
            db = load_db()
            user = db.get("users", {}).get(uid_str)
        if not user:
            return jsonify({"ok": False, "error": "user not found"}), 404
        ensure_user_defaults(user)
        enabled = bool(user.get("miner_enabled", False))

    return jsonify({
        "ok": True,
        "tg_id": uid_str,
        "username": user.get("username", "-"),
        "miner_enabled": enabled,
    })


@app.route("/api/auth/start", methods=["POST"])
def api_auth_start():
    client_ip = get_client_ip(request)
    code = f"gf_{secrets.token_urlsafe(6)}"
    with db_lock:
        db = load_db()
        known_ids_by_ip = db.get("ip_index", {}).get(client_ip, [])
        db["sessions"][code] = {
            "status": "pending",
            "captcha": "",
            "verified": False,
            "user": None,
            "ip": client_ip,
            "known_tg_ids_on_ip": known_ids_by_ip,
            "created_at": now_str(),
        }
        save_db(db, push_pin=False, write_derived=False)

    return jsonify({
        "ok": True,
        "code": code,
        "bot_username": REGISTER_BOT_USERNAME,
        "ip": client_ip,
        "known_users_on_ip": len(known_ids_by_ip),
        "url": build_register_bot_url(code),
    })


@app.route("/api/auth/poll/<code>", methods=["GET"])
def api_auth_poll(code: str):
    with db_lock:
        db = load_db()
        sess = db["sessions"].get(code)
    if not sess:
        return jsonify({"ok": False, "error": "Сессия не найдена"}), 404
    return jsonify({
        "ok": True,
        "status": sess.get("status", "pending"),
        "verified": bool(sess.get("verified")),
    })


@app.route("/api/auth/verify", methods=["POST"])
def api_auth_verify():
    body = request.get_json(silent=True) or {}
    code = (body.get("code") or "").strip()
    entered = (body.get("captcha") or "").strip().upper()
    client_ip = get_client_ip(request)

    with db_lock:
        db = load_db()
        sess = db["sessions"].get(code)
        if not sess:
            return jsonify({"ok": False, "error": "Сессия не найдена"}), 404
        if sess.get("status") != "confirmed" or not sess.get("user"):
            return jsonify({"ok": False, "error": "Сначала нажми «Да» в Telegram-боте"}), 400

        expected = (sess.get("captcha") or "").strip().upper()
        if len(entered) != 8 or entered != expected:
            return jsonify({"ok": False, "error": "Неверная капча: введите ровно 8 символов из бота"}), 400

        sess["verified"] = True
        sess["verify_ip"] = client_ip
        uid_str = str(sess["user"]["id"])

        if uid_str in db["users"]:
            u = ensure_user_defaults(db["users"][uid_str])
            u["last_seen"] = now_str()
            for ip_cand in (client_ip, sess.get("ip")):
                if ip_cand:
                    record_user_ip(u, ip_cand)
                    ip_bucket = db["ip_index"].setdefault(ip_cand, [])
                    if int(uid_str) not in ip_bucket:
                        ip_bucket.append(int(uid_str))

        save_db(db, push_pin=True, write_derived=True)
        user = db["users"].get(uid_str) or sess["user"]

    return jsonify({"ok": True, "user": user})


@app.route("/api/items", methods=["GET"])
def api_get_items():
    q = (request.args.get("q") or "").strip().lower()
    platform = (request.args.get("platform") or "All").strip()

    with db_lock:
        db = load_db()
        items = db.get("items", [])

    out = []
    for it in items:
        if platform.lower() != "all" and it.get("platform", "").lower() != platform.lower():
            continue
        if q:
            tags = it.get("search_tags", [])
            tags_text = " ".join(tags) if isinstance(tags, list) else str(tags)
            funcs = it.get("functions", [])
            funcs_text = " ".join(funcs) if isinstance(funcs, list) else str(funcs)
            blob = " ".join([
                it.get("name", ""),
                it.get("short_info", ""),
                it.get("desc", ""),
                it.get("version", ""),
                it.get("platform", ""),
                it.get("more_info", ""),
                funcs_text,
                tags_text,
            ]).lower()
            if q not in blob:
                continue

        clean = {k: v for k, v in it.items() if k != "search_tags"}
        clean_desc = clean_description(clean.get("short_info") or clean.get("desc") or "")
        if clean_desc:
            clean["short_info"] = clean_desc
            clean["desc"] = clean_desc
        clean["media_url"] = resolve_item_icon_url(clean)
        out.append(clean)

    return jsonify({"ok": True, "items": out})


@app.route("/api/items", methods=["POST"])
def api_add_item():
    body = request.get_json(silent=True) or {}
    try:
        tg_id = int(body.get("tg_id"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Некорректный ID"}), 403

    if tg_id != ADMIN_ID:
        return jsonify({"ok": False, "error": "Доступ запрещён"}), 403

    name = (body.get("name") or "").strip()
    download_url = (body.get("download_url") or "").strip()
    if not name or not download_url:
        return jsonify({"ok": False, "error": "Укажи название и ссылку на файл"}), 400

    raw_tags = body.get("search_tags", "")
    if isinstance(raw_tags, str):
        tags = [t.strip().lstrip("#") for t in raw_tags.split(",") if t.strip()]
    elif isinstance(raw_tags, list):
        tags = [str(t).strip().lstrip("#") for t in raw_tags if str(t).strip()]
    else:
        tags = []

    raw_funcs = body.get("functions", "")
    if isinstance(raw_funcs, str):
        funcs = [f.strip(" •-") for f in raw_funcs.replace(",", "\n").splitlines() if f.strip(" •-")]
    elif isinstance(raw_funcs, list):
        funcs = [str(f).strip() for f in raw_funcs if str(f).strip()]
    else:
        funcs = []

    short_info = clean_description((body.get("short_info") or "").strip())
    media_type = (body.get("media_type") or "image").strip()
    media_url, local_filepath = save_uploaded_media((body.get("media_url") or "").strip(), media_type)

    new_item = {
        "id": f"soft_{secrets.token_hex(4)}",
        "name": name,
        "platform": (body.get("platform") or "Android").strip(),
        "version": (body.get("version") or "1.0").strip(),
        "short_info": short_info,
        "desc": short_info,
        "search_tags": tags,
        "functions": funcs,
        "more_info": (body.get("more_info") or "").strip(),
        "download_url": download_url,
        "media_type": media_type,
        "media_url": media_url,
        "msg_ids": [],
        "channel_message_id": None,
        "channel_post_link": "—",
        "downloads_count": 0,
        "created_at": now_str(),
    }

    if body.get("post_to_channel"):
        msg_id, post_link = publish_item_to_channel(new_item, local_filepath)
        if msg_id:
            new_item["msg_ids"] = [int(msg_id)]
            new_item["channel_message_id"] = int(msg_id)
            new_item["channel_post_link"] = post_link
            cached = fetch_and_save_icon_from_channel(int(msg_id))
            if cached:
                cache_name, _ = cached
                base = SITE_URL.rstrip("/") if SITE_URL.startswith("http") else request.host_url.rstrip("/")
                new_item["media_url"] = f"{base}/uploads/{cache_name}"

    with db_lock:
        db = load_db()
        db["items"].insert(0, new_item)
        save_db(db, push_pin=True, write_derived=True)

    return jsonify({"ok": True, "item": {k: v for k, v in new_item.items() if k != "search_tags"}})


@app.route("/api/items/<item_id>", methods=["DELETE"])
def api_delete_item(item_id: str):
    body = request.get_json(silent=True) or {}
    tg_id_param = body.get("tg_id") or request.args.get("tg_id")
    try:
        tg_id = int(tg_id_param)
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Некорректный ID"}), 403

    if tg_id != ADMIN_ID:
        return jsonify({"ok": False, "error": "Только для администратора"}), 403

    with db_lock:
        db = load_db()
        before = len(db["items"])
        target = next((x for x in db["items"] if x.get("id") == item_id), None)
        db["items"] = [x for x in db["items"] if x.get("id") != item_id]
        if len(db["items"]) == before:
            return jsonify({"ok": False, "error": "Файл не найден"}), 404

        if target and "/uploads/" in (target.get("media_url") or ""):
            fname = target["media_url"].split("/uploads/", 1)[1].split("?", 1)[0]
            fpath = os.path.join(UPLOADS_DIR, os.path.basename(fname))
            if os.path.isfile(fpath):
                try:
                    os.remove(fpath)
                except Exception:
                    pass

        save_db(db, push_pin=True, write_derived=True)

    return jsonify({"ok": True, "deleted_id": item_id})


@app.route("/api/items/<item_id>/download", methods=["POST"])
def api_track_download(item_id: str):
    body = request.get_json(silent=True) or {}
    raw_uid = body.get("tg_id")
    uid_str = str(raw_uid) if raw_uid is not None else ""
    client_ip = get_client_ip(request)

    with db_lock:
        db = load_db()
        item = next((x for x in db["items"] if x.get("id") == item_id), None)
        if not item:
            return jsonify({"ok": False, "error": "Файл не найден"}), 404

        item["downloads_count"] = int(item.get("downloads_count", 0)) + 1
        item_name = item.get("name", item_id)

        if uid_str and uid_str in db["users"]:
            u = ensure_user_defaults(db["users"][uid_str])
            u["downloads_count"] = int(u.get("downloads_count", 0)) + 1
            u["last_seen"] = now_str()
            record_user_ip(u, client_ip)
            ip_bucket = db["ip_index"].setdefault(client_ip, [])
            if int(uid_str) not in ip_bucket:
                ip_bucket.append(int(uid_str))
            dl_map = u.setdefault("downloaded_files", {})
            dl_map[item_name] = int(dl_map.get(item_name, 0)) + 1

        save_db(db, push_pin=True, write_derived=True)

    return jsonify({"ok": True, "downloads_count": item["downloads_count"]})


# ================= TELEGRAM BOT =================

def fetch_channel_message_text(chat_id: str | int, message_id: int) -> str:
    fwd = tg_api("forwardMessage", {
        "chat_id": ADMIN_ID,
        "from_chat_id": chat_id,
        "message_id": int(message_id),
    })
    if not fwd.get("ok"):
        return ""
    msg_obj = fwd.get("result") or {}
    copied_id = msg_obj.get("message_id")
    raw_text = msg_obj.get("caption") or msg_obj.get("text") or ""
    if copied_id:
        tg_api("deleteMessage", {"chat_id": ADMIN_ID, "message_id": copied_id})
    return raw_text


def handle_update_db_command(chat_id: int | str) -> int:
    pull_res = pull_all_files_from_pinned_message(force=True)
    pulled_files = pull_res.get("fetched") or []

    updated_count = 0
    icons_synced = 0
    with db_lock:
        db = load_db()
        items = db.get("items", [])

        for it in items:
            if not isinstance(it, dict):
                continue
            mids = get_item_msg_ids(it)
            if not mids:
                continue

            current_desc = clean_description(it.get("short_info") or it.get("desc") or "")
            if not current_desc:
                raw_caption = fetch_channel_message_text(CHANNEL_ID, mids[0]) or fetch_channel_message_text(STORAGE_CHANNEL_ID, mids[0])
                cleaned = clean_description(raw_caption)
                if cleaned:
                    it["short_info"] = cleaned
                    it["desc"] = cleaned
                    updated_count += 1
            else:
                it["short_info"] = current_desc
                it["desc"] = current_desc

            cached = fetch_and_save_icon_from_channel(mids[0])
            if cached:
                cache_name, _ = cached
                it["media_url"] = f"{SITE_URL.rstrip('/')}/uploads/{cache_name}"
                icons_synced += 1

        if has_meaningful_data(db):
            save_db(db, push_pin=True, force_pin=True, write_derived=True)

    pulled_str = ", ".join(f"<code>{f}</code>" for f in pulled_files) if pulled_files else "не найдены"
    tg_api("sendMessage", {
        "chat_id": chat_id,
        "text": (
            "✅ <b>База и иконки обновлены</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"• Файлов из закрепа: {pulled_str}\n"
            f"• Подтянуто описаний: <b>{updated_count}</b>\n"
            f"• Иконок из канала: <b>{icons_synced}</b>"
        ),
        "parse_mode": "HTML",
    })
    return updated_count


def build_miner_status_view(db: dict) -> tuple[str, list[list[dict]]]:
    users = list((db.get("users") or {}).values())
    if not users:
        return "📭 <b>Пользователей пока нет.</b>", []

    enabled_cnt = sum(1 for u in users if ensure_user_defaults(u).get("miner_enabled"))
    lines = [
        "🎛 <b>Панель управления пользователями</b>",
        f"Всего: <b>{len(users)}</b>  |  🟢 ON: <b>{enabled_cnt}</b>  |  🔴 OFF: <b>{len(users) - enabled_cnt}</b>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]
    keyboard_rows: list[list[dict]] = []

    for idx, u in enumerate(users, start=1):
        ensure_user_defaults(u)
        uid = u.get("id")
        name = u.get("name") or "User"
        enabled = bool(u.get("miner_enabled", False))
        badge = "🟢 ON" if enabled else "🔴 OFF"
        mention = format_user_mention(u)

        lines.append(
            f"{idx}. {mention} — <b>{name}</b>\n"
            f"   └ Статус: <b>{badge}</b>"
        )
        keyboard_rows.append([
            {"text": f"🟢 Вкл {uid}", "callback_data": f"set_miner:{uid}:1"},
            {"text": f"🔴 Выкл {uid}", "callback_data": f"set_miner:{uid}:0"},
        ])

    return "\n".join(lines), keyboard_rows


def send_miner_status_panel(chat_id: int | str, db: dict) -> None:
    text, rows = build_miner_status_view(db)
    payload: dict = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
    }
    if rows:
        payload["reply_markup"] = {"inline_keyboard": rows}
    tg_api("sendMessage", payload)


def format_admin_stats(db: dict) -> list[str]:
    users = list(db.get("users", {}).values())
    items = db.get("items", [])
    ip_index = db.get("ip_index", {})
    cur_online, max_online, max_at = prune_and_get_online(db)
    total_downloads = sum(int(u.get("downloads_count", 0)) for u in users)

    now_ts = time.time()
    active_users = 0
    for u in users:
        seen_ts = parse_ts(u.get("last_seen") or u.get("reg_time") or "")
        if seen_ts and (now_ts - seen_ts) <= 86400:
            active_users += 1
    inactive_users = max(0, len(users) - active_users)

    top_users = sorted(users, key=lambda x: int(x.get("downloads_count", 0)), reverse=True)[:5]
    top_lines = []
    for idx, tu in enumerate(top_users, start=1):
        t_name = tu.get("name", "User")
        t_mention = format_user_mention(tu)
        t_dl = int(tu.get("downloads_count", 0))
        top_lines.append(f"  {idx}. {t_mention} — <b>{t_name}</b> — <b>{t_dl}</b> скач.")
    top_block = "\n".join(top_lines) if top_lines else "  Пока нет данных"

    max_at_part = f" (<code>{max_at}</code>)" if max_at else ""
    header = (
        "📊 <b>Статистика GoatList</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Текущий онлайн: <b>{cur_online}</b>\n"
        f"• Максимальный онлайн: <b>{max_online}</b>{max_at_part}\n"
        f"• Всего пользователей: <b>{len(users)}</b>\n"
        f"• Активных (24ч): <b>{active_users}</b> | Неактивных: <b>{inactive_users}</b>\n"
        f"• Уникальных IP: <b>{len(ip_index)}</b>\n"
        f"• Файлов в каталоге: <b>{len(items)}</b>\n"
        f"• Всего скачиваний: <b>{total_downloads}</b>\n\n"
        f"🏆 <b>Топ по скачиваниям:</b>\n{top_block}\n\n"
        "👥 <b>Пользователи:</b>\n"
    )

    if not users:
        return [header + "Пока никого нет."]

    messages = []
    cur = header

    for i, u in enumerate(users, start=1):
        ensure_user_defaults(u)
        uid = u.get("id")
        name = u.get("name", "User")
        mention = format_user_mention(u)
        miner_badge = "🟢 ON" if u.get("miner_enabled") else "🔴 OFF"
        reg = u.get("reg_time", "—")
        seen = u.get("last_seen", reg)
        last_ip = u.get("last_ip", "unknown")
        all_ips = ", ".join(u.get("ips", [])) or last_ip
        dl_cnt = int(u.get("downloads_count", 0))
        dl_files = u.get("downloaded_files") or {}

        files_str = ", ".join(f"{fname} ×{cnt}" for fname, cnt in dl_files.items()) if dl_files else "ничего не скачивал"

        entry = (
            f"{i}. {mention} — <b>{name}</b> [{miner_badge}]\n"
            f"   ├ Профиль: <a href='tg://user?id={uid}'>tg://user?id={uid}</a>\n"
            f"   ├ IP: <code>{last_ip}</code> (все: <code>{all_ips}</code>)\n"
            f"   ├ Регистрация: <code>{reg}</code>\n"
            f"   ├ Активность: <code>{seen}</code>\n"
            f"   ├ Скачано файлов: <b>{dl_cnt}</b>\n"
            f"   └ Файлы: <i>{files_str}</i>\n\n"
        )

        if len(cur) + len(entry) > 3800:
            messages.append(cur)
            cur = entry
        else:
            cur += entry

    if cur:
        messages.append(cur)

    return messages


def on_message(msg: dict):
    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    from_user = msg.get("from") or {}
    sender_id = int(from_user.get("id") or chat_id or 0)
    text = (msg.get("text") or "").strip()

    if not chat_id:
        return

    cmd_name = text.split()[0].split("@")[0].lower() if text else ""

    if cmd_name == "/miner_stts":
        if sender_id == ADMIN_ID:
            pull_all_files_from_pinned_message(force=False)
            with db_lock:
                db = load_db()
            send_miner_status_panel(chat_id, db)
        else:
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": "⛔ Эта команда доступна только администратору.",
            })
        return

    if cmd_name == "/update_db":
        if sender_id == ADMIN_ID:
            handle_update_db_command(chat_id)
        else:
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": "⛔ Эта команда доступна только администратору.",
            })
        return

    if cmd_name == "/stats":
        if sender_id == ADMIN_ID:
            pull_all_files_from_pinned_message(force=False)
            with db_lock:
                db = load_db()
                if has_meaningful_data(db):
                    write_all_derived_files(db)
            for part in format_admin_stats(db):
                tg_api("sendMessage", {
                    "chat_id": chat_id,
                    "text": part,
                    "parse_mode": "HTML",
                })
        else:
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": "⛔ Эта команда доступна только администратору.",
            })
        return

    if cmd_name == "/start":
        parts = text.split(maxsplit=1)
        code = parts[1].strip() if len(parts) > 1 else ""
        uid = int(from_user.get("id") or chat_id)
        profile_link = f"<a href='tg://user?id={uid}'>ID {uid}</a>"

        with db_lock:
            db = load_db()
            sess = db["sessions"].get(code) if code else None
            already_registered = str(uid) in db.get("users", {})
            reg_time = db["users"][str(uid)].get("reg_time", "—") if already_registered else ""

        if already_registered and not sess:
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": (
                    "✨ <b>GoatList</b>\n"
                    f"Вы уже зарегистрированы ({profile_link}).\n"
                    f"Дата регистрации: <code>{reg_time}</code>"
                ),
                "parse_mode": "HTML",
            })
            return

        if sess:
            prefix = (
                f"Вы уже были зарегистрированы (<code>{reg_time}</code>).\n"
                if already_registered
                else ""
            )
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": (
                    "🔐 <b>GoatList — Вход и регистрация</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━\n"
                    f"{prefix}Профиль: {profile_link}\n"
                    "Подтверждаете вход?"
                ),
                "parse_mode": "HTML",
                "reply_markup": {
                    "inline_keyboard": [
                        [
                            {"text": "✅ Подтвердить", "callback_data": f"confirm:{code}"},
                            {"text": "❌ Отменить", "callback_data": f"cancel:{code}"},
                        ]
                    ]
                },
            })
        else:
            tg_api("sendMessage", {
                "chat_id": chat_id,
                "text": (
                    "✨ <b>GoatList</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━\n"
                    f"Бот: <code>@{REGISTER_BOT_USERNAME}</code>\n"
                    f"Ваш профиль: {profile_link}\n"
                    "Для входа откройте ссылку регистрации на сайте."
                ),
                "parse_mode": "HTML",
            })


def on_callback(cb: dict):
    cb_id = cb.get("id")
    data = (cb.get("data") or "").strip()
    from_user = cb.get("from") or {}
    sender_id = int(from_user.get("id") or 0)
    msg_obj = cb.get("message") or {}
    chat_id = (msg_obj.get("chat") or {}).get("id")
    message_id = msg_obj.get("message_id")

    if not chat_id or ":" not in data:
        return

    if data.startswith("set_miner:"):
        if sender_id != ADMIN_ID:
            tg_api("answerCallbackQuery", {"callback_query_id": cb_id, "text": "Нет доступа"})
            return

        parts = data.split(":")
        if len(parts) != 3:
            return
        _, target_uid, state_flag = parts
        new_state = state_flag == "1"

        with db_lock:
            db = load_db()
            user = db.get("users", {}).get(str(target_uid))
            if not user:
                tg_api("answerCallbackQuery", {"callback_query_id": cb_id, "text": "Пользователь не найден"})
                return
            ensure_user_defaults(user)
            user["miner_enabled"] = new_state
            save_db(db, push_pin=True, write_derived=True)
            panel_text, panel_rows = build_miner_status_view(db)

        badge = "🟢 ON" if new_state else "🔴 OFF"
        mention = format_user_mention(user)

        if message_id and panel_rows:
            tg_api("editMessageText", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": panel_text,
                "parse_mode": "HTML",
                "reply_markup": {"inline_keyboard": panel_rows},
            })

        tg_api("answerCallbackQuery", {
            "callback_query_id": cb_id,
            "text": f"ID {target_uid}: {'ON' if new_state else 'OFF'}",
        })
        tg_api("sendMessage", {
            "chat_id": chat_id,
            "text": f"🎛 Обновлён статус для {mention}: <b>{badge}</b>",
            "parse_mode": "HTML",
        })
        return

    action, code = data.split(":", 1)

    if action == "cancel":
        tg_api("answerCallbackQuery", {"callback_query_id": cb_id, "text": "Отменено"})
        if message_id:
            tg_api("editMessageReplyMarkup", {
                "chat_id": chat_id,
                "message_id": message_id,
                "reply_markup": {"inline_keyboard": []},
            })
        tg_api("sendMessage", {"chat_id": chat_id, "text": "❌ Регистрация отменена."})
        return

    if action == "confirm":
        uid = int(from_user.get("id") or chat_id)
        first = from_user.get("first_name") or "User"
        last = from_user.get("last_name") or ""
        full_name = f"{first} {last}".strip()
        uname = f"@{from_user['username']}" if from_user.get("username") else "-"
        ts = now_str()
        captcha = gen_captcha_8()

        with db_lock:
            db = load_db()
            sess = db["sessions"].get(code)
            if not sess:
                tg_api("answerCallbackQuery", {"callback_query_id": cb_id, "text": "Код устарел"})
                return

            sess_ip = (sess.get("ip") or "unknown").strip()
            uid_key = str(uid)

            if uid_key not in db["users"]:
                db["users"][uid_key] = ensure_user_defaults({
                    "id": uid,
                    "name": full_name,
                    "username": uname,
                    "miner_enabled": False,
                    "reg_time": ts,
                    "last_seen": ts,
                    "last_ip": sess_ip,
                    "ips": [sess_ip] if sess_ip else [],
                    "downloads_count": 0,
                    "downloaded_files": {},
                })
            else:
                u = ensure_user_defaults(db["users"][uid_key])
                u["name"] = full_name
                u["username"] = uname
                u["last_seen"] = ts
                record_user_ip(u, sess_ip)

            ip_bucket = db.setdefault("ip_index", {}).setdefault(sess_ip, [])
            if uid not in ip_bucket:
                ip_bucket.append(uid)

            user_snap = db["users"][uid_key]
            sess["status"] = "confirmed"
            sess["captcha"] = captcha
            sess["verified"] = False
            sess["user"] = user_snap
            save_db(db, push_pin=True, write_derived=True)

        if message_id:
            tg_api("editMessageReplyMarkup", {
                "chat_id": chat_id,
                "message_id": message_id,
                "reply_markup": {"inline_keyboard": []},
            })

        tg_api("answerCallbackQuery", {"callback_query_id": cb_id, "text": "Подтверждено"})
        tg_api("sendMessage", {
            "chat_id": chat_id,
            "text": (
                "✅ <b>Регистрация подтверждена</b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                "Вернитесь на сайт и введите код из 8 символов:\n\n"
                f"<code>{captcha}</code>"
            ),
            "parse_mode": "HTML",
        })


def polling_thread():
    tg_api("deleteWebhook", {"drop_pending_updates": False})
    offset = None
    while True:
        try:
            params = {"timeout": POLL_TIMEOUT_SECONDS}
            if offset is not None:
                params["offset"] = offset
            r = requests.get(f"{TG_API}/getUpdates", params=params, timeout=POLL_TIMEOUT_SECONDS + 10)
            payload = r.json()
            if not payload.get("ok"):
                err_code = payload.get("error_code")
                desc = str(payload.get("description") or "")
                print(f"[BOT POLLING WARN] code={err_code} desc={desc}", flush=True)
                time.sleep(CONFLICT_RETRY_DELAY if err_code == 409 else ERROR_RETRY_DELAY)
                continue

            for upd in payload.get("result", []):
                offset = upd["update_id"] + 1
                if "message" in upd:
                    on_message(upd["message"])
                elif "callback_query" in upd:
                    on_callback(upd["callback_query"])
        except Exception as e:
            print(f"[BOT POLLING EXC] {e}", flush=True)
            time.sleep(ERROR_RETRY_DELAY)


def ensure_bot_polling_started() -> None:
    global _BOT_POLLING_STARTED
    with _BOT_POLLING_LOCK:
        if _BOT_POLLING_STARTED:
            return
        with db_lock:
            restored = restore_db_from_channel_if_needed()
            init_db = load_db()
            if not restored and has_meaningful_data(init_db):
                write_all_derived_files(init_db)
        threading.Thread(target=polling_thread, daemon=True).start()
        _BOT_POLLING_STARTED = True
        print("[BOT] Polling thread started", flush=True)


ensure_bot_polling_started()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"GoatList server running on {SITE_URL} (port {port}) | DB TXT: {DATABASE_TXT_FILE}", flush=True)
    app.run(host="0.0.0.0", port=port, debug=False)
