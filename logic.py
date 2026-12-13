import calendar
from datetime import datetime, timedelta

def parse_12h(time_str, ampm):
    parts = time_str.strip().split(":")
    h = max(1, min(12, int(parts[0])))
    m = max(0, min(59, int(parts[1])))
    if ampm == "PM" and h != 12:
        h24 = h + 12
    elif ampm == "AM" and h == 12:
        h24 = 0
    else:
        h24 = h
    return h24, m, f"{h:02d}:{m:02d} {ampm}"

def add_interval_step(dt, val, unit):
    if unit == "Minutes":
        return dt + timedelta(minutes=val)
    if unit == "Hours":
        return dt + timedelta(hours=val)
    if unit == "Days":
        return dt + timedelta(days=val)
    if unit == "Months":
        m = dt.month - 1 + val
        y = dt.year + m // 12
        m = m % 12 + 1
        d = min(dt.day, calendar.monthrange(y, m)[1])
        return dt.replace(year=y, month=m, day=d)
    if unit == "Years":
        y = dt.year + val
        d = min(dt.day, calendar.monthrange(y, dt.month)[1])
        return dt.replace(year=y, day=d)
    return dt

def generate_interval_schedule(val, unit, use_window, start_str, start_ap, end_str, end_ap, start_date_str):
    if val <= 0:
        return [], ""

    # Short intervals (Minutes / Hours) repeat inside a daily time window
    if unit in ("Minutes", "Hours"):
        sh, sm = (0, 0) if not use_window else parse_12h(start_str, start_ap)[:2]
        eh, em = (23, 59) if not use_window else parse_12h(end_str, end_ap)[:2]
        base = datetime(2026, 1, 1)
        curr = base.replace(hour=sh, minute=sm)
        end_dt = base.replace(hour=eh, minute=em)
        if end_dt < curr:
            end_dt += timedelta(days=1)

        times = []
        while curr <= end_dt and len(times) < 200:
            times.append(curr.strftime("%I:%M %p"))
            curr = add_interval_step(curr, val, unit)
        preview = " -> ".join(times[:4]) + (f" ... ({len(times)})" if len(times) > 4 else "")
        return times, preview

    # Calendar intervals (Days / Months / Years) generate exact future dates + time
    sh, sm, time_lbl = parse_12h(start_str, start_ap)
    y, m, d = [int(x) for x in start_date_str.strip().split("-")]
    curr = datetime(y, m, d, sh, sm)
    dates = []
    for _ in range(60):
        dates.append(curr.strftime("%Y-%m-%d %I:%M %p"))
        curr = add_interval_step(curr, val, unit)
    preview = " -> ".join(x.split(" ")[0] for x in dates[:3]) + f" at {time_lbl}"
    return dates, preview
