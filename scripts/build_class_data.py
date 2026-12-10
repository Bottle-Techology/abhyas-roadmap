#!/usr/bin/env python3
"""Build class-data.js for the Abhyas stakeholder dashboard.

Reads the Abhyas app exports in data/private/ plus the lookup files in data/,
classifies every session, and writes pre-aggregated KPIs to class-data.js
(no teacher emails, no raw rows). Also prints and writes a reconciliation of
manually logged class counts against the app counts.

Usage:  python3 scripts/build_class_data.py
Standard library only. Output is deterministic for the same inputs.
"""
import csv
import datetime as dt
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PRIVATE = os.path.join(DATA, "private")
OUT_JS = os.path.join(ROOT, "class-data.js")
OUT_RECON = os.path.join(DATA, "reconciliation.csv")

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
UNKNOWN = "Unknown"
UNKNOWN_SCHOOL = "Unknown school"
UNNAMED = "Unnamed teacher"
DIMENSIONS = ["teacher", "school", "municipality", "subject", "grade", "topic"]


class InputError(Exception):
    pass


# ── loading ──────────────────────────────────────────────────────────────────

def read_csv(path, required, label, optional=False):
    if not os.path.exists(path):
        if optional:
            return None
        raise InputError(f"Missing input: {label} ({os.path.relpath(path, ROOT)})")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        missing = [c for c in required if c not in cols]
        if missing:
            raise InputError(f"{label} ({os.path.relpath(path, ROOT)}) is missing column(s): {', '.join(missing)}")
        return list(reader)


def load_inputs():
    cfg_path = os.path.join(DATA, "config.json")
    if not os.path.exists(cfg_path):
        raise InputError("Missing input: config (data/config.json)")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    pt_path = os.path.join(DATA, "platform-totals.json")
    platform = None
    if os.path.exists(pt_path):
        with open(pt_path, encoding="utf-8") as f:
            platform = json.load(f)
    return {
        "config": cfg,
        "platform": platform,
        "users": read_csv(os.path.join(PRIVATE, "users.csv"), [], "users export", optional=True),
        "app_schools": read_csv(os.path.join(PRIVATE, "schools.csv"), ["school_name"], "app schools export",
                                optional=True),
        "sessions": read_csv(os.path.join(PRIVATE, "sessions.csv"),
                             ["session_id", "teacher_email", "subject", "started_at", "duration_minutes"],
                             "sessions export"),
        "classes": read_csv(os.path.join(PRIVATE, "classes.csv"),
                            ["class_name", "school", "subject", "created_date"], "classes export"),
        "attendance": read_csv(os.path.join(PRIVATE, "attendance.csv"),
                               ["session_date", "avg_minutes_in_class", "smartboard_joins"],
                               "attendance export", optional=True),
        "teachers": read_csv(os.path.join(PRIVATE, "teachers.csv"), ["email", "display_name"], "teachers lookup"),
        "schools": read_csv(os.path.join(DATA, "schools.csv"),
                            ["name", "short_name", "municipality", "role", "status", "onboarded_on"], "schools lookup"),
        "municipalities": read_csv(os.path.join(DATA, "municipalities.csv"),
                                   ["name", "signed_on", "counts_toward_fy_target"], "municipalities lookup"),
        "holidays": read_csv(os.path.join(DATA, "holidays.csv"), ["date", "name"], "holiday calendar"),
        "manual": read_csv(os.path.join(DATA, "manual-weekly.csv"),
                           ["period_start", "period_end", "manual_classes"], "manual counts", optional=True) or [],
    }


# ── export formats ───────────────────────────────────────────────────────────
# The app's exports changed on Nov 27, 2026 (class_id, grade, teacher_name, students_joined …).
# Map the newer column names onto the ones the rules below use, so both formats work.
ALIASES = {
    "sessions": {"school_name": "school", "attendee_count": "students_joined"},
    "classes": {"teacher": "teacher_email", "session_count": "sessions_held"},
    "attendance": {"teacher": "teacher_email"},
}


def normalise(inp):
    for kind, pairs in ALIASES.items():
        rows = inp.get(kind)
        if not rows:
            continue
        for r in rows:
            for old, new in pairs.items():
                if old not in r and new in r:
                    r[old] = r[new]
        missing = [old for old in pairs if old not in rows[0]]
        if missing:
            sys.exit(f"ERROR: {kind} export has none of the columns {missing} (or their new names)")
    for kind in ("sessions", "classes"):
        for r in inp.get(kind) or []:
            g = (r.get("grade") or "").strip()
            r["grade"] = grade_from_name(g) or g if g else ""
    if inp.get("users") and "user_type" in inp["users"][0]:
        # school admin accounts date each school's onboarding (account creation)
        admin_dates = {}
        for u in inp["users"]:
            if u["user_type"].strip().lower() == "school admin" and u.get("school", "").strip() and u.get("joined_date", "").strip():
                k, d = u["school"].strip(), u["joined_date"].strip()[:10]
                admin_dates[k] = min(admin_dates.get(k, d), d)
        inp["school_account_dates"] = admin_dates
        types = Counter(u["user_type"].strip().lower() for u in inp["users"])
        # account created dates, for the teachers/students onboarded trend
        inp["account_dates"] = {kind: sorted(dt.date.fromisoformat(u["joined_date"].strip()[:10]) for u in inp["users"]
                                             if u["user_type"].strip().lower() == kind and u.get("joined_date", "").strip())
                                for kind in ("teacher", "student")}
        teachers = [u for u in inp["users"] if u["user_type"].strip().lower() == "teacher"]
        inp["user_counts"] = {
            "total_teachers": types.get("teacher", 0),
            "verified_teachers": sum(1 for u in teachers if u.get("teacher_verification", "").strip().lower() == "verified"),
            "total_students": types.get("student", 0),
            "total_municipalities": types.get("municipality admin", 0),
        }
        # account created dates per total, for "+N this week" on the platform totals
        # (verified teachers: the export has no verification date, so their account date is used)
        def jd(u):
            d = u.get("joined_date", "").strip()[:10]
            return dt.date.fromisoformat(d) if d else None
        inp["user_count_dates"] = {
            "total_teachers": [jd(u) for u in teachers],
            "verified_teachers": [jd(u) for u in teachers
                                  if u.get("teacher_verification", "").strip().lower() == "verified"],
            "total_students": [jd(u) for u in inp["users"] if u["user_type"].strip().lower() == "student"],
            "total_municipalities": [jd(u) for u in inp["users"] if u["user_type"].strip().lower() == "municipality admin"],
        }
        # record lists behind the clickable platform totals (no emails, no student names)
        def tr(u):
            return [u.get("name", "").strip() or "Unnamed teacher", u.get("school", "").strip(),
                    u.get("municipality", "").strip(), u.get("teacher_type", "").strip(),
                    u.get("teacher_verification", "").strip(), u.get("joined_date", "").strip()[:10],
                    to_int(u.get("classes_created"))]
        tcols = ["Name", "School", "Municipality", "Type", "Verification", "Joined", "Classes created"]
        inp["user_lists"] = {
            "total_teachers": {"columns": tcols, "rows": [tr(u) for u in teachers]},
            "verified_teachers": {"columns": tcols, "rows": [tr(u) for u in teachers
                                  if u.get("teacher_verification", "").strip().lower() == "verified"]},
            "total_municipalities": {"columns": ["Municipality", "District", "Account created"],
                                     "rows": [[u.get("municipality", "").strip(), u.get("district", "").strip(),
                                               u.get("joined_date", "").strip()[:10]] for u in inp["users"]
                                              if u["user_type"].strip().lower() == "municipality admin"]},
        }
        inp["users"] = teachers
    return inp


# ── rules ────────────────────────────────────────────────────────────────────

def to_int(v, default=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default


def parse_hhmm(s):
    h, m = s.split(":")
    return dt.time(int(h), int(m))


def nepal_time(text, offset_min):
    """Timestamps with a zone (the pre-Nov 27 exports, UTC) are converted to Nepal time.
    Timestamps without one (exports from Nov 27, 2026, e.g. "2026-11-27 11:05") are already Nepal time."""
    t = dt.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    if t.tzinfo is None:
        return t
    return t.astimezone(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(minutes=offset_min)


def week_start(d, start_day):
    return d - dt.timedelta(days=(d.weekday() - DAYS.index(start_day)) % 7)


def is_test_account(email, cfg):
    e = (email or "").strip().lower()
    if e in {a.lower() for a in cfg.get("test_accounts", [])}:
        return True
    return any(e.endswith("@" + dom.lower()) for dom in cfg.get("test_account_domains", []))


def day_type(d, holidays):
    if d in holidays:
        return "holiday"
    if d.weekday() == 5:
        return "saturday"
    if d.weekday() == 6:
        return "sunday"
    return "weekday"


def classify(duration, attendees, cfg):
    if duration < cfg["exclude_below_minutes"]:
        return "excluded"
    if duration < cfg["live_class_min_minutes"]:
        return "short"
    if attendees < cfg.get("live_class_min_attendees", 1):
        return "recorded_no_attendees"
    return "live"


def infer_mode(start, holidays, cfg):
    school_day = DAYS[start.weekday()] in cfg["school_days"] and start.date() not in holidays
    in_hours = parse_hhmm(cfg["school_hours"]["start"]) <= start.time() < parse_hhmm(cfg["school_hours"]["end"])
    return "classroom" if school_day and in_hours else "home"


GRADE_RE = re.compile(r"\b(?:class|grade)\s*[-:]?\s*(\d{1,2})\b", re.I)
SEE_RE = re.compile(r"\bSEE\b")


def grade_from_name(name):
    m = GRADE_RE.search(name or "")
    if m and 1 <= int(m.group(1)) <= 12:
        return str(int(m.group(1)))
    if SEE_RE.search(name or ""):
        return "10"
    return None


def norm(s):
    return (s or "").strip().lower()


# ── build ────────────────────────────────────────────────────────────────────

def platform_lists(inp):
    """Rows behind each clickable platform total. Students are deliberately not listed (minors' names)."""
    lists = dict(inp.get("user_lists") or {})
    if inp.get("app_schools"):
        admin = inp.get("school_account_dates") or {}
        lists["total_schools"] = {
            "columns": ["School", "Municipality", "Teachers", "Sessions", "Last session", "Account created", "Active"],
            "rows": [[s["school_name"].strip(), s.get("municipality", "").strip(), to_int(s.get("teacher_count")),
                      to_int(s.get("session_count")), (s.get("last_session_date") or "").strip()[:10],
                      admin.get(s["school_name"].strip(), ""),
                      "yes" if (s.get("is_active") or "").strip().lower() in ("true", "1", "yes") else "no"]
                     for s in inp["app_schools"]]}
    if inp["classes"] and "status" in inp["classes"][0]:
        ccols = ["Class", "Teacher", "School", "Subject", "Grade", "Sessions held", "Created"]
        for key, statuses in (("finished_classes", ("finished",)), ("canceled_classes", ("canceled", "cancelled"))):
            rows = [[c.get("class_name", "").strip(), (c.get("teacher_name") or "").strip() or "Unnamed teacher",
                     c.get("school", "").strip(), c.get("subject", "").strip(), c.get("grade", ""),
                     to_int(c.get("sessions_held")), c.get("created_date", "").strip()[:10]]
                    for c in inp["classes"] if c["status"].strip().lower() in statuses]
            lists[key] = {"columns": ccols, "rows": sorted(rows, key=lambda r: r[6], reverse=True)}
    return lists


def build(inp):
    cfg = inp["config"]
    off = cfg.get("timezone_offset_minutes", 345)
    wday = cfg.get("week_starts_on", "Sunday")
    # single days, plus periods with an end_date (e.g. the Dashain–Tihar school holidays);
    # a named festival day keeps its own name inside a period
    holidays, holiday_periods = {}, []
    for h in inp["holidays"]:
        if not h["date"].strip():
            continue
        a = dt.date.fromisoformat(h["date"].strip())
        end = (h.get("end_date") or "").strip()
        if end:
            b = dt.date.fromisoformat(end)
            holiday_periods.append({"name": h["name"].strip(), "start": a.isoformat(), "end": b.isoformat()})
            while a <= b:
                holidays.setdefault(a, h["name"].strip())
                a += dt.timedelta(days=1)
        else:
            holidays[a] = h["name"].strip()
    warnings = []

    # The app export's teacher_name is the source of truth; teachers.csv only fills gaps
    # (older exports had no names). Lower-case names are title-cased for display.
    names = {}
    for s in inp["sessions"]:
        n = (s.get("teacher_name") or "").strip()
        if n:
            names.setdefault(norm(s["teacher_email"]), n.title() if n == n.lower() else n)
    for t in inp["teachers"]:
        if t["display_name"].strip() and t.get("source", "").strip() != "unknown":
            names.setdefault(norm(t["email"]), t["display_name"].strip())
    schools = {s["name"].strip(): s for s in inp["schools"]}

    def school_info(name):
        name = (name or "").strip()
        if not name:
            return UNKNOWN_SCHOOL, UNKNOWN
        if name.lower() == "independent":  # teacher with no school (newer exports)
            return "Independent teacher (no school)", UNKNOWN
        s = schools.get(name)
        if not s:
            warnings.append(f"School not in data/schools.csv: {name}")
            return name, UNKNOWN
        return s["short_name"].strip() or name, s["municipality"].strip() or UNKNOWN

    # classes: index for linking, grade, scheduled vs held
    class_by_id = {}
    class_index = defaultdict(list)
    sched = defaultdict(lambda: {"created": 0, "held": 0, "not_held": 0})
    for c in inp["classes"]:
        if is_test_account(c["teacher"], cfg):
            continue
        grade = (c.get("grade") or "").strip() or None
        rec = {"topic": c["class_name"].strip() or UNKNOWN,
               "grade": grade or grade_from_name(c["class_name"]),
               "grade_recorded": bool(grade)}
        if (c.get("class_id") or "").strip():
            class_by_id[c["class_id"].strip()] = rec
        if c["created_date"].strip():
            cd = dt.date.fromisoformat(c["created_date"].strip()[:10])
            if to_int(c["session_count"]) > 0:  # a class that never ran cannot be a session's class
                class_index[(norm(c["teacher"]), norm(c["school"]), norm(c["subject"]), cd)].append(rec)
            w = week_start(cd, wday).isoformat()
            sched[w]["created"] += 1
            if to_int(c["session_count"]) > 0:
                sched[w]["held"] += 1
            else:
                sched[w]["not_held"] += 1

    # sessions
    seen = set()
    rows = []
    any_recorded_mode = False
    any_receiver = False
    for s in inp["sessions"]:
        sid = s["session_id"].strip()
        if not sid or sid in seen:
            continue
        seen.add(sid)
        if is_test_account(s["teacher_email"], cfg):
            continue
        cid = (s.get("class_id") or "").strip()
        if cid and class_by_id and cid not in class_by_id:
            # the class was deleted in the app after the sessions export was taken
            warnings.append(f"Session {sid} skipped: its class {cid} ({(s.get('class_name') or '').strip()}, "
                            f"{s['started_at'].strip()[:16]}) is not in the classes export (deleted)")
            continue
        start = nepal_time(s["started_at"], off)
        d = start.date()
        kind = classify(to_int(s["duration_minutes"]), to_int(s["attendee_count"]), cfg)
        if kind == "excluded":
            continue
        rec_mode = norm(s.get("class_mode"))
        if rec_mode in ("classroom", "home"):
            mode, any_recorded_mode = rec_mode, True
        else:
            mode = infer_mode(start, holidays, cfg)
        if (s.get("receiver_schools") or "").strip():
            any_receiver = True
        link = None
        if (s.get("class_id") or "").strip():
            link = class_by_id.get(s["class_id"].strip())
        else:
            cands = class_index.get((norm(s["teacher_email"]), norm(s["school_name"]), norm(s["subject"]), d), [])
            if len(cands) == 1:
                link = cands[0]
        school, muni = school_info(s["school_name"])
        rows.append({
            "date": d,
            "week": week_start(d, wday).isoformat(),
            "kind": kind,
            "attendees": to_int(s["attendee_count"]),
            "day_type": day_type(d, holidays),
            "mode": mode,
            "teacher_key": norm(s["teacher_email"]),
            "teacher": names.get(norm(s["teacher_email"])) or UNNAMED,
            "school": school,
            "municipality": muni,
            "subject": s["subject"].strip() or UNKNOWN,
            "grade": (s.get("grade") or "").strip() or (link or {}).get("grade") or UNKNOWN,
            "topic": (link or {}).get("topic") or UNKNOWN,
        })
    if not rows:
        raise InputError("The sessions export has no usable sessions.")

    first = min(r["date"] for r in rows)
    last = max(r["date"] for r in rows)
    weeks = []
    w = week_start(first, wday)
    while w <= last:
        weeks.append(w)
        w += dt.timedelta(days=7)

    def blank_week(ws):
        return {"start": ws.isoformat(), "end": (ws + dt.timedelta(days=6)).isoformat(),
                "live": 0, "short": 0, "recorded_no_attendees": 0, "attendees": 0, "no_logins": 0,
                "day_type": {"weekday": 0, "saturday": 0, "sunday": 0, "holiday": 0},
                "mode": {"classroom": 0, "home": 0},
                "new_teachers": 0, "by": {k: Counter() for k in DIMENSIONS}}

    wk = {ws.isoformat(): blank_week(ws) for ws in weeks}
    overall = {k: Counter() for k in DIMENSIONS}
    teacher_first_week = {}
    for r in sorted(rows, key=lambda r: (r["date"], r["teacher_key"])):
        b = wk[r["week"]]
        if r["kind"] != "live":
            b[r["kind"]] += 1
            continue
        b["live"] += 1
        b["attendees"] += r["attendees"]
        if r["attendees"] == 0:
            b["no_logins"] += 1
        b["day_type"][r["day_type"]] += 1
        b["mode"][r["mode"]] += 1
        for k in DIMENSIONS:
            b["by"][k][r[k]] += 1
            overall[k][r[k]] += 1
        teacher_first_week.setdefault(r["teacher_key"], r["week"])
    for wkey in teacher_first_week.values():
        wk[wkey]["new_teachers"] += 1

    # onboarding history (schools + municipalities)
    # A school counts as onboarded once its account exists in the Abhyas app. The app schools
    # export is the truth when present; otherwise the lookup's account_in_app column.
    app_names = ({r["school_name"].strip() for r in inp["app_schools"]}
                 if inp.get("app_schools") is not None else None)

    def has_account(s):
        if app_names is not None:
            return s["name"].strip() in app_names
        return s.get("account_in_app", "").strip().lower() in ("yes", "true", "1")

    if app_names is not None:
        for s in inp["schools"]:
            listed = s.get("account_in_app", "").strip().lower() in ("yes", "true", "1")
            if listed != has_account(s):
                warnings.append(f"schools.csv account_in_app for {s['name'].strip()} disagrees with the app "
                                f"schools export (set it to {'yes' if has_account(s) else 'no'})")
        known = {s["name"].strip() for s in inp["schools"]}
        for n in sorted(app_names - known):
            warnings.append(f"App school not in data/schools.csv: {n}")

    onboarded_schools = [s for s in inp["schools"] if has_account(s)]
    # The school admin account's creation date in the users export is the onboarding date
    # when present; otherwise schools.csv onboarded_on.
    acct = inp.get("school_account_dates") or {}
    for s in onboarded_schools:
        d = acct.get(s["name"].strip())
        if d:
            s["onboarded_on"] = d
        elif not s["onboarded_on"].strip():
            warnings.append(f"No onboarded_on (account creation) date for {s['name'].strip()}: "
                            f"counted from the latest week only")
    last_week_end = weeks[-1] + dt.timedelta(days=6)

    def onboarded(s, upto):
        d = s["onboarded_on"].strip()
        return dt.date.fromisoformat(d) <= upto if d else upto >= last_week_end

    def signed(m, upto):
        return m["signed_on"].strip() and dt.date.fromisoformat(m["signed_on"].strip()) <= upto

    cum = 0
    for ws in weeks:
        b = wk[ws.isoformat()]
        end = ws + dt.timedelta(days=6)
        cum += b["live"]
        b["cumulative_live"] = cum
        b["schools_onboarded"] = sum(1 for s in onboarded_schools if onboarded(s, end))
        b["municipalities"] = sum(1 for m in inp["municipalities"] if signed(m, end))
        acc = inp.get("account_dates")
        if acc:
            b["teachers_onboarded"] = sum(1 for d in acc["teacher"] if d <= end)
            b["students_onboarded"] = sum(1 for d in acc["student"] if d <= end)
        b["by"] = {k: dict(sorted(v.items())) for k, v in b["by"].items()}

    # attendance export extras (optional)
    att = None
    if inp["attendance"] is not None:
        mins = [to_int(a["avg_minutes_in_class"], None) for a in inp["attendance"]
                if not is_test_account(a["teacher"], cfg)]
        mins = [m for m in mins if m]
        att = {"rows": len(inp["attendance"]),
               "avg_minutes_in_class": round(sum(mins) / len(mins), 1) if mins else None,
               "sessions_with_smartboard_joins": sum(1 for a in inp["attendance"]
                                                     if to_int(a["smartboard_joins"]) > 0)}

    roles = Counter(s["role"].strip() for s in onboarded_schools)
    live_total = sum(b["live"] for b in wk.values())

    data = {
        "meta": {
            "refreshed": last.isoformat(),
            "first_session": first.isoformat(),
            "last_session": last.isoformat(),
            "week_starts_on": wday,
            "rules": {
                "live_class_min_minutes": cfg["live_class_min_minutes"],
                "live_class_min_attendees": cfg.get("live_class_min_attendees", 1),
                "exclude_below_minutes": cfg["exclude_below_minutes"],
                "school_hours": cfg["school_hours"],
                "school_days": cfg["school_days"],
            },
            "mode_estimated": not any_recorded_mode,
            "grade_estimated": not any(c.get("grade_recorded") for v in class_index.values() for c in v),
            "receiver_recorded": any_receiver,
            "targets": cfg.get("targets", {}),
            "holiday_periods": holiday_periods,
        },
        "totals": {
            "live": live_total,
            "short": sum(b["short"] for b in wk.values()),
            "recorded_no_attendees": sum(b["recorded_no_attendees"] for b in wk.values()),
            "attendees": sum(b["attendees"] for b in wk.values()),
            "no_logins": sum(b["no_logins"] for b in wk.values()),
            "teachers": len(teacher_first_week),
            "day_type": {k: sum(b["day_type"][k] for b in wk.values()) for k in ("weekday", "saturday", "sunday", "holiday")},
            "mode": {k: sum(b["mode"][k] for b in wk.values()) for k in ("classroom", "home")},
            "by": {k: dict(sorted(v.items())) for k, v in overall.items()},
        },
        "weeks": [wk[ws.isoformat()] for ws in weeks],
        "scheduled": [{"week": k, **v} for k, v in sorted(sched.items())],
        "schools": {
            "onboarded": len(onboarded_schools),
            "streamers": roles.get("streamer", 0),
            "receivers": roles.get("receiver", 0),
            "local": roles.get("local", 0),
            "list": [{"name": s["short_name"].strip(), "municipality": s["municipality"].strip(),
                      "role": s["role"].strip(), "status": s["status"].strip(),
                      "onboarded_on": s["onboarded_on"].strip(), "account_in_app": has_account(s)}
                     for s in inp["schools"]],
        },
        "municipalities": {
            "signed": len([m for m in inp["municipalities"] if m["signed_on"].strip()]),
            "fy_signed": len([m for m in inp["municipalities"] if m["signed_on"].strip()
                              and m["counts_toward_fy_target"].strip().lower() in ("yes", "true", "1")]),
            "list": [{"name": m["name"].strip(), "signed_on": m["signed_on"].strip(),
                      "map_id": m.get("map_id", "").strip(),
                      "fy": m["counts_toward_fy_target"].strip().lower() in ("yes", "true", "1")}
                     for m in inp["municipalities"]],
        },
        "attendance_export": att,
    }

    # platform totals: counted from the app exports; platform-totals.json gives the labels and order
    pt = inp.get("platform")
    computed = dict(inp.get("user_counts") or {})
    count_dates = dict(inp.get("user_count_dates") or {})
    if inp.get("app_schools") is not None:
        computed["total_schools"] = len(inp["app_schools"])
        admin = inp.get("school_account_dates") or {}
        count_dates["total_schools"] = [dt.date.fromisoformat(admin[n]) if admin.get(n) else None
                                        for n in (s["school_name"].strip() for s in inp["app_schools"])]
        if "is_active" in (inp["app_schools"][0] if inp["app_schools"] else {}):
            computed["pending_schools"] = sum(1 for s in inp["app_schools"]
                                              if s["is_active"].strip().lower() not in ("true", "1", "yes"))
    if inp["classes"] and "status" in inp["classes"][0]:
        st = Counter(c["status"].strip().lower() for c in inp["classes"])
        computed.update({"total_classes": len(inp["classes"]), "finished_classes": st.get("finished", 0),
                         "canceled_classes": st.get("canceled", 0) + st.get("cancelled", 0)})
        # a class's end date (its last scheduled day; created date if missing) dates it for "+N this week"
        def cd(c):
            d = ((c.get("end_date") or "").strip() or (c.get("created_date") or "").strip())[:10]
            return dt.date.fromisoformat(d) if d else None
        for key, statuses in (("finished_classes", ("finished",)), ("canceled_classes", ("canceled", "cancelled"))):
            count_dates[key] = [cd(c) for c in inp["classes"] if c["status"].strip().lower() in statuses]
    if pt and computed:
        # only totals counted from the exports are shown (decided Nov 27, 2026)
        pt = {**pt, "totals": [[k, label, computed[k]] for k, label, _ in pt["totals"] if k in computed],
              "exports_as_of": last.isoformat(),
              "from_exports": sorted(k for k, *_ in pt["totals"] if k in computed)}
    if pt:
        totals = {k: v for k, _, v in pt["totals"]}
        checks = []
        if inp.get("users") is not None:
            checks.append(("total_teachers", len(inp["users"]), "users.csv rows"))
        if inp.get("app_schools") is not None:
            checks.append(("total_schools", len(inp["app_schools"]), "schools.csv rows"))
        checks.append(("total_classes", len(inp["classes"]), "classes.csv rows"))
        for key, n, what in checks:
            if key in totals and totals[key] != n:
                warnings.append(f"platform-totals.json {key}={totals[key]} but {what}={n}")
        data["platform"] = {"as_of": pt.get("as_of", ""), "source": pt.get("source", ""),
                            "exports_as_of": pt.get("exports_as_of", ""), "from_exports": pt.get("from_exports", []),
                            "week_start": week_start(last, wday).isoformat(),
                            "totals": [{"key": k, "label": label, "value": v,
                                        **({"week": sum(1 for d in count_dates[k] if d and d >= week_start(last, wday))}
                                           if k in count_dates else {})}
                                       for k, label, v in pt["totals"]],
                            "lists": {k: v for k, v in platform_lists(inp).items() if k in totals}}
    else:
        data["platform"] = None

    # reconciliation
    live_by_date = Counter(r["date"] for r in rows if r["kind"] == "live")
    recon = []
    for m in inp["manual"]:
        a, b = dt.date.fromisoformat(m["period_start"]), dt.date.fromisoformat(m["period_end"])
        app = sum(n for d, n in live_by_date.items() if a <= d <= b)
        man = to_int(m["manual_classes"])
        recon.append({"period_start": a.isoformat(), "period_end": b.isoformat(),
                      "manual": man, "app_live": app, "difference": man - app})
    data["reconciliation"] = recon
    return data, recon, sorted(set(warnings))


def main():
    try:
        inp = normalise(load_inputs())
        data, recon, warnings = build(inp)
    except (InputError, ValueError, KeyError) as e:
        print(f"ERROR: {e}\nclass-data.js was not changed.", file=sys.stderr)
        return 1

    body = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if "@" in body:
        print("ERROR: output contains '@' (possible email address). class-data.js was not changed.", file=sys.stderr)
        return 1
    js = ("// Generated by scripts/build_class_data.py. Do not edit by hand.\n"
          f"window.CLASS_DATA = {body};\n")
    tmp = OUT_JS + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(js)
    os.replace(tmp, OUT_JS)

    with open(OUT_RECON, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_start", "period_end", "manual", "app_live", "difference"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(recon)

    t = data["totals"]
    print(f"class-data.js written: {t['live']} classes held ({t['no_logins']} with no student log-ins), "
          f"{t['short']} short, {t['recorded_no_attendees']} recorded without attendees, "
          f"sessions {data['meta']['first_session']} "
          f"to {data['meta']['last_session']}")
    print("\nReconciliation (manual vs app classes held):")
    print(f"  {'period':25} {'manual':>6} {'app':>5} {'diff':>5}")
    for r in recon:
        print(f"  {r['period_start'] + ' to ' + r['period_end']:25} {r['manual']:>6} {r['app_live']:>5} {r['difference']:>5}")
    for wmsg in warnings:
        print(f"WARNING: {wmsg}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
