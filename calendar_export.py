# -*- coding: utf-8 -*-
"""Calendar Export (.ics) and Social Share Generator for European Hockey Trips."""

import os
import uuid
from datetime import datetime, timedelta

def generate_ics_content(item, pricing, origin="BRS"):
    """Generates standard RFC 5545 iCalendar (.ics) string with Outbound, Game, and Return events."""
    start_date_str = pricing.get("start_date") or item.get("start_date", "2026-11-20")
    end_date_str = pricing.get("end_date") or item.get("end_date", "2026-11-22")
    
    # Parse dates
    try:
        dt_start = datetime.strptime(start_date_str, "%Y-%m-%d")
        dt_end = datetime.strptime(end_date_str, "%Y-%m-%d")
    except Exception:
        dt_start = datetime(2026, 11, 20)
        dt_end = datetime(2026, 11, 22)
            
    out_airport = pricing.get("out_airport", "BER")
    ret_airport = pricing.get("ret_airport", "BER")
    city = item.get("city", "Europe")
    arena = item.get("arena", "Arena")
    matchup = item.get("matchup", item.get("title", "Hockey Match"))
    league = item.get("league_name", "European Hockey")
    
    # Event 1: Outbound Flight (Friday afternoon/evening)
    out_dt_start = dt_start.replace(hour=14, minute=0)
    out_dt_end = dt_start.replace(hour=17, minute=0)
    
    # Event 2: Hockey Match Day (Saturday or Friday puck drop)
    # Default puck drop: 19:30 on Friday or 16:30 on Sunday
    game_dt_start = dt_start.replace(hour=19, minute=30)
    game_dt_end = dt_start.replace(hour=22, minute=0)
    
    # Event 3: Return Flight (Sunday afternoon/evening)
    ret_dt_start = dt_end.replace(hour=16, minute=0)
    ret_dt_end = dt_end.replace(hour=19, minute=0)
    
    now_stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    
    def fmt_dt(dt):
        return dt.strftime("%Y%m%dT%H%M%S")
        
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//EU Hockey Weekend Radar//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:EU Hockey Trip - " + item.get("city", "Europe"),
        
        # Event 1: Outbound Flight
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@euhockeyradar",
        f"DTSTAMP:{now_stamp}",
        f"DTSTART:{fmt_dt(out_dt_start)}",
        f"DTEND:{fmt_dt(out_dt_end)}",
        f"SUMMARY:✈️ Flight: {origin} ➔ {out_airport} ({item.get('city', '')})",
        f"LOCATION:{origin} Airport",
        f"DESCRIPTION:Outbound flight for European Hockey Weekend.\\nFlights info: {item.get('flights', '')}\\nGoogle Flights Link: {pricing.get('out_url', '')}",
        "STATUS:CONFIRMED",
        "END:VEVENT",
        
        # Event 2: Game Face-Off
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@euhockeyradar",
        f"DTSTAMP:{now_stamp}",
        f"DTSTART:{fmt_dt(game_dt_start)}",
        f"DTEND:{fmt_dt(game_dt_end)}",
        f"SUMMARY:🏒 {matchup} ({league})",
        f"LOCATION:{arena}, {city}",
        f"DESCRIPTION:European Hockey Matchday at {arena}!\\nTerrace/Stehplatz: {item.get('terrace_stand_name', 'Fan Curve')}\\nTransit Hack: {item.get('transit', '')}\\nTicket Info: {pricing.get('ticket_agent', '')}",
        "STATUS:CONFIRMED",
        "END:VEVENT",
        
        # Event 3: Return Flight
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@euhockeyradar",
        f"DTSTAMP:{now_stamp}",
        f"DTSTART:{fmt_dt(ret_dt_start)}",
        f"DTEND:{fmt_dt(ret_dt_end)}",
        f"SUMMARY:✈️ Return Flight: {ret_airport} ➔ {origin}",
        f"LOCATION:{ret_airport} Airport",
        f"DESCRIPTION:Return flight home.\\nReturn Flights info: {item.get('flights', '')}\\nGoogle Flights Link: {pricing.get('ret_url', '')}",
        "STATUS:CONFIRMED",
        "END:VEVENT",
        
        "END:VCALENDAR"
    ]
    return "\r\n".join(lines)

def format_share_text(item, pricing, origin="BRS", currency="GBP", sym="£"):
    """Formats an emoji-rich WhatsApp/Discord trip summary for sharing with friends."""
    total_standing = pricing.get("total_standing_gbp")
    standing_ticket = pricing.get("standing_gbp", 25)
    flight_str = pricing.get("flight_str", "Unquoted")
    beer_info = item.get("beer_price", "€5.00")
    terrace = item.get("terrace_stand_name", "Ultras Standing Curve")
    
    dh_line = ""
    if item.get("is_double_header"):
        dh_line = f"🔥 DOUBLE-HEADER: {item.get('double_header_info', 'Multi-match weekend')}\n"

    tot_pkg_str = f"~{sym}{total_standing} standing" if total_standing is not None else "Flights unquoted (Check link below)"
    flight_src_str = f" • Source: {pricing.get('source')}" if pricing.get('flight_gbp') is not None and pricing.get('source') else ""
        
    return (
        f"🏒 *EUROPEAN HOCKEY ROAD TRIP* 🇩🇪🇨🇭🇨🇿\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚔️ *Matchup:* {item.get('matchup', item.get('title'))}\n"
        f"📅 *Dates:* {item.get('dates')}\n"
        f"🏟️ *Arena:* {item.get('arena')} ({item.get('city')})\n"
        f"{dh_line}"
        f"✈️ *Flights:* Direct {origin} ➔ {pricing.get('out_airport')} ({flight_str}{flight_src_str})\n"
        f"🎟️ *Match Ticket:* ~{sym}{standing_ticket} ({terrace})\n"
        f"🍺 *Beer Index:* {beer_info}\n"
        f"🏨 *Est. 2-Night Hotel:* ~{sym}{item.get('hotel_est_gbp', 120)}\n"
        f"💰 *Total Package Est:* {tot_pkg_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👉 Official Tickets: {item.get('ticket_url', pricing.get('ticket_agent', 'Available online'))}\n"
        f"👉 Google Flights: {pricing.get('out_url', '')}\n"
        f"Who's in? 🍻"
    )

