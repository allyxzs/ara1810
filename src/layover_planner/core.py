"""Core of ARA 1810 Flight Layover Planner.

For each connection: layover minutes (overnight aware) minus the time the
connection really needs (minimum connect + terminal change + immigration
+ separate-ticket recheck) = buffer, risk band, score, recommendations.
Pure functions, standard library only.
"""

TERMINAL_MINUTES = 20
IMMIGRATION_MINUTES = 35
RECHECK_BAG_MINUTES = 30
RECHECK_NOBAG_MINUTES = 10


def _parse_hhmm(value, field):
    try:
        h, m = str(value).split(":")
        h, m = int(h), int(m)
    except (ValueError, AttributeError):
        raise ValueError(f"{field} must be HH:MM") from None
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"{field} must be HH:MM within a day")
    return h * 60 + m


def band_for(buffer_minutes):
    if buffer_minutes >= 90:
        return "comfortable"
    if buffer_minutes >= 30:
        return "ok"
    if buffer_minutes >= 0:
        return "tight"
    return "risky"


def check_connection(conn, min_connect=45):
    if not isinstance(conn, dict):
        raise ValueError("each connection must be an object")
    cid = str(conn.get("id") or "").strip()
    airport = str(conn.get("airport") or "").strip()
    if not cid or not airport:
        raise ValueError("each connection needs id and airport")
    arrive = _parse_hhmm(conn.get("arrive"), f"{cid}.arrive")
    depart = _parse_hhmm(conn.get("depart"), f"{cid}.depart")
    overnight = depart <= arrive
    layover = depart - arrive + (1440 if overnight else 0)
    terminal = bool(conn.get("terminalChange"))
    international = bool(conn.get("international"))
    separate = bool(conn.get("separateTicket"))
    bag = bool(conn.get("checkedBag"))
    required = min_connect
    if terminal:
        required += TERMINAL_MINUTES
    if international:
        required += IMMIGRATION_MINUTES
    if separate:
        required += RECHECK_BAG_MINUTES if bag else RECHECK_NOBAG_MINUTES
    buffer_minutes = layover - required
    band = band_for(buffer_minutes)
    score = max(0, min(100, round(50 + buffer_minutes * 0.5)))
    recs = []
    if band == "risky":
        recs.append("consider_earlier_flight")
    if terminal:
        recs.append("leave_terminal_early")
    if international:
        recs.append("immigration_first")
    if separate and bag:
        recs.append("recheck_bags")
    if band in ("tight", "risky"):
        recs.append("keep_documents_ready")
    if band == "comfortable" and layover >= 180:
        recs.append("lounge_time")
    return {
        "id": cid, "airport": airport,
        "arrive": conn.get("arrive"), "depart": conn.get("depart"),
        "overnight": overnight, "layoverMinutes": layover,
        "requiredMinutes": required, "bufferMinutes": buffer_minutes,
        "band": band, "score": score,
        "terminalChange": terminal, "international": international,
        "separateTicket": separate, "checkedBag": bag,
        "recommendations": recs,
    }


def check(data):
    if not isinstance(data, dict):
        raise ValueError("input must be an object with connections")
    conns = data.get("connections")
    if not isinstance(conns, list) or not conns:
        raise ValueError("connections must be a non-empty array")
    min_connect = data.get("minConnectMinutes", 45)
    if not isinstance(min_connect, (int, float)) or not 10 <= min_connect <= 240:
        raise ValueError("minConnectMinutes must be between 10 and 240")
    min_connect = int(min_connect)
    checked = [check_connection(c, min_connect) for c in conns]
    ids = [c["id"] for c in checked]
    if len(set(ids)) != len(ids):
        raise ValueError("connection ids must be unique")
    tightest = min(checked, key=lambda c: c["bufferMinutes"])
    warnings = []
    if any(c["band"] == "risky" for c in checked):
        warnings.append("risky_connection")
    if any(c["band"] == "tight" for c in checked):
        warnings.append("tight_connection")
    if any(c["layoverMinutes"] > 720 for c in checked):
        warnings.append("long_layover")
    if any(c["separateTicket"] for c in checked):
        warnings.append("separate_ticket")
    recs = []
    for c in checked:
        for r in c["recommendations"]:
            if r not in recs:
                recs.append(r)
    recs.append("confirm_with_airline")
    return {
        "agente": "ara1810", "referenceDate": "2026-12-18",
        "input": {"minConnectMinutes": min_connect, "connections": conns},
        "connections": checked,
        "summary": {
            "count": len(checked),
            "risky": sum(1 for c in checked if c["band"] == "risky"),
            "tight": sum(1 for c in checked if c["band"] == "tight"),
            "comfortable": sum(1 for c in checked if c["band"] == "comfortable"),
            "avgBufferMinutes": round(sum(c["bufferMinutes"] for c in checked) / len(checked)),
            "minBufferMinutes": tightest["bufferMinutes"],
            "tightestId": tightest["id"],
            "totalLayoverMinutes": sum(c["layoverMinutes"] for c in checked),
            "warnings": warnings, "recommendations": recs,
        },
    }


DEMO = {'minConnectMinutes': 45, 'connections': [{'id': 'C1', 'airport': 'Lisbon LIS', 'arrive': '08:10', 'depart': '10:40', 'international': True, 'checkedBag': True}, {'id': 'C2', 'airport': 'Madrid MAD', 'arrive': '12:05', 'depart': '13:00', 'terminalChange': True}, {'id': 'C3', 'airport': 'Frankfurt FRA', 'arrive': '15:20', 'depart': '18:50', 'international': True, 'separateTicket': True, 'checkedBag': True}, {'id': 'C4', 'airport': 'Amsterdam AMS', 'arrive': '20:15', 'depart': '21:35'}, {'id': 'C5', 'airport': 'Paris CDG', 'arrive': '23:40', 'depart': '06:20', 'terminalChange': True, 'international': True}]}


def demo():
    return check(DEMO)


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


def chart_svg(result=None):
    """Deterministic SVG: buffer minutes per connection (red below zero)."""
    result = result or demo()
    conns = result["connections"]
    W, H, left, right, top, bottom = 880, 460, 70, 30, 64, 78
    plot_w, plot_h = W - left - right, H - top - bottom
    lo = min(-60, min(c["bufferMinutes"] for c in conns))
    hi = max(120, max(c["bufferMinutes"] for c in conns))
    span = hi - lo
    y = lambda v: top + plot_h - (v - lo) / span * plot_h
    slot = plot_w / len(conns)
    bar_w = min(84, slot * 0.56)
    colors = {"comfortable": "#4ade80", "ok": "#60a5fa", "tight": "#facc15", "risky": "#f87171"}
    parts = []
    for v in range(int(lo // 60 * 60), int(hi) + 1, 60):
        parts.append(
            f'<line x1="{left}" y1="{y(v):.1f}" x2="{W - right}" y2="{y(v):.1f}" '
            f'stroke="#1c3557" stroke-width="1"/>'
            f'<text x="{left - 10}" y="{y(v) + 4:.1f}" fill="#8fb0d8" font-size="12" '
            f'text-anchor="end">{v}m</text>')
    for i, c in enumerate(conns):
        x = left + slot * i + (slot - bar_w) / 2
        buf = c["bufferMinutes"]
        y0, y1 = sorted((y(0), y(buf)))
        parts.append(
            f'<rect x="{x:.1f}" y="{y0:.1f}" width="{bar_w:.1f}" height="{max(3, y1 - y0):.1f}" '
            f'rx="7" fill="{colors[c["band"]]}"/>'
            f'<text x="{x + bar_w / 2:.1f}" y="{(y(buf) - 10 if buf >= 0 else y(buf) + 20):.1f}" '
            f'fill="#eff6ff" font-size="14" font-weight="bold" text-anchor="middle">'
            f'{"+" if buf >= 0 else ""}{buf}m</text>'
            f'<text x="{x + bar_w / 2:.1f}" y="{H - bottom + 24}" fill="#c7ddf7" font-size="13" '
            f'text-anchor="middle">{_esc(c["id"])}</text>'
            f'<text x="{x + bar_w / 2:.1f}" y="{H - bottom + 44}" fill="#7d9cc4" font-size="10.5" '
            f'text-anchor="middle">{_esc(c["airport"])}</text>')
    zero = y(0)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-label="Buffer minutes per connection">\n'
        f'<rect width="{W}" height="{H}" fill="#081120"/>\n'
        f'<text x="{left}" y="34" fill="#eff6ff" font-family="system-ui,sans-serif" '
        f'font-size="21" font-weight="bold">ARA 1810 · Flight Layover — buffer per connection</text>\n'
        f'<text x="{left}" y="54" fill="#8fb0d8" font-family="system-ui,sans-serif" font-size="13">'
        f'Fictional demo connections · 2026-12-18 · below zero = likely misconnect</text>\n'
        f'<g font-family="system-ui,sans-serif">\n' + "\n".join(parts) + "\n"
        f'<line x1="{left}" y1="{zero:.1f}" x2="{W - right}" y2="{zero:.1f}" '
        f'stroke="#f9fafb" stroke-width="2" stroke-dasharray="7 6"/>\n</g>\n</svg>\n')
