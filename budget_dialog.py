import webbrowser
# -*- coding: utf-8 -*-
"""Interactive Weekend Budget Customizer Dialog for EU Hockey Groundhoppers.
Allows fans to dynamically customize nights, hotel tiers, ticket standing vs seated,
cabin baggage, and daily pints to see live visual cost breakdowns.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSlider, QRadioButton, QButtonGroup, QCheckBox,
    QProgressBar, QApplication, QMessageBox
)

class BudgetCustomizerDialog(QDialog):
    def __init__(self, item, pricing, pricing_engine, parent=None):
        super().__init__(parent)
        self.item = item
        self.pricing = pricing
        self.pricing_engine = pricing_engine

        # Default customizer state
        self.nights = self.pricing.get("nights", 2)
        self.accom_data = self.pricing_engine.get_accommodation_data(self.item)
        self.flight_opts = self.pricing_engine.get_flight_extension_options(self.item)
        self.active_extension_key = "standard"
        
        accom_opts = self.accom_data.get("options", [])
        self.budget_rate = accom_opts[0].get("est_gbp", 40) if len(accom_opts) > 0 else 40
        self.standard_rate = accom_opts[1].get("est_gbp", int(self.item.get("hotel_est_gbp", 120) / 2)) if len(accom_opts) > 1 else max(55, int(self.item.get("hotel_est_gbp", 120) / 2))
        self.comfort_rate = accom_opts[2].get("est_gbp", 110) if len(accom_opts) > 2 else 110
        self.hotel_rate_per_night = self.standard_rate
        self.ticket_type = "standing" # 'standing' or 'seated'
        self.include_cabin_bag = False
        self.cabin_bag_fee = 45
        self.pints_per_day = 4
        self.pint_price = self.item.get("pint_index_gbp", 4.5)
        self.transit_cost = self.item.get("transit_est_gbp", 18)

        self.init_ui()
        self.recalculate()

    def init_ui(self):
        self.setWindowTitle(f"Trip Budget Estimator • {self.item.get('title')}")
        self.resize(520, 620)
        self.setMinimumSize(440, 500)

        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        bg_col = "#141724" if is_dark else "#f8fafc"
        text_col = "#ffffff" if is_dark else "#0f172a"
        card_bg = "#1e2230" if is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.09)" if is_dark else "#e2e8f0"
        accent_col = "#60cdff" if is_dark else "#0078d4"
        sub_col = "#94a3b8" if is_dark else "#64748b"
        green_col = "#34d399" if is_dark else "#059669"

        slider_groove = "#33333d" if is_dark else "#e2e8f0"
        slider_groove_border = "#3e3e4a" if is_dark else "#cbd5e1"
        slider_handle = "#60cdff" if is_dark else "#0078d4"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QFrame.cardBox {{
                background-color: {card_bg};
                border: 1px solid {border_col};
                border-radius: 8px;
                padding: 10px;
            }}
            QLabel {{
                color: {text_col};
            }}
            QRadioButton, QCheckBox {{
                color: {text_col};
                font-size: 11px;
                spacing: 6px;
            }}
            QPushButton {{
                background-color: {'#24283b' if is_dark else '#f1f5f9'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {'#323852' if is_dark else '#e2e8f0'};
                border-color: {accent_col};
            }}
            QSlider::groove:horizontal {{
                border: 1px solid {slider_groove_border};
                height: 6px;
                background: {slider_groove};
                border-radius: 3px;
            }}
            QSlider::sub-page:horizontal {{
                background: #0078d4;
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {slider_handle};
                border: 1px solid #005a9e;
                width: 16px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 8px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Header Hero
        header_card = QFrame()
        header_card.setProperty("class", "cardBox")
        hc_l = QVBoxLayout(header_card)
        hc_l.setSpacing(2)

        flag = ""
        league = self.item.get("league_name", "Europe")
        title_lbl = QLabel(f"<b>{flag} {self.item.get('title')}</b>")
        title_lbl.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {accent_col};")
        title_lbl.setWordWrap(True)
        hc_l.addWidget(title_lbl)

        sub_lbl = QLabel(f"{self.item.get('arena')} ({self.item.get('city')}) • {league}")
        sub_lbl.setStyleSheet(f"font-size: 11px; color: {sub_col};")
        hc_l.addWidget(sub_lbl)
        layout.addWidget(header_card)

        # 1. Flight & Luggage Card
        flight_card = QFrame()
        flight_card.setProperty("class", "cardBox")
        fc_l = QVBoxLayout(flight_card)
        fc_l.setSpacing(6)

        fc_title = QLabel("<b>Flights & Baggage:</b>")
        fc_l.addWidget(fc_title)

        if self.pricing.get("flight_gbp") is not None:
            f_txt = f"• Direct Flight ({self.pricing['origin']} ➔ {self.pricing['out_airport']}): <b>{self.pricing_engine.format_money(self.pricing['flight_gbp'])}</b> ({self.pricing.get('flight_time', '')})"
            raw_source = self.pricing.get("source") or ("Live Amadeus GDS" if self.pricing.get("is_api") else "Live Google Flights")
            src_icon = "🟢" if self.pricing.get("is_api") else "🔵"
            prov_text = f"{src_icon} <b>Price Source:</b> {raw_source}"
            if self.pricing.get("updated_at"):
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(self.pricing["updated_at"])
                    prov_text += f" • <i>Scanned {dt.strftime('%d %b %H:%M')}</i>"
                except Exception:
                    pass
        else:
            f_txt = f"• Direct Flight ({self.pricing['origin']} ➔ {self.pricing['out_airport']}): <b>Unquoted</b>"
            prov_text = "⚪ <b>Price Source:</b> Unquoted (No live API or webscrape quote cached)"

        f_info = QLabel(f_txt)
        f_info.setWordWrap(True)
        f_info.setStyleSheet(f"font-size: 11px; color: {text_col};")
        fc_l.addWidget(f_info)

        self.f_prov_lbl = QLabel(prov_text)
        self.f_prov_lbl.setStyleSheet(f"font-size: 10.5px; color: {'#38bdf8' if is_dark else '#0284c7'};")
        self.f_prov_lbl.setWordWrap(True)
        fc_l.addWidget(self.f_prov_lbl)

        # Compare Across All Flight Portals Button
        f_act_row = QHBoxLayout()
        f_act_row.setSpacing(6)
        btn_compare_sources = QPushButton("🔍 Compare Sites (Google Flights, Skyscanner, Kayak & Airlines)")
        btn_compare_sources.setProperty("class", "secondaryBtn")
        btn_compare_sources.setFixedHeight(26)
        btn_compare_sources.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_compare_sources.setToolTip("Compare this route across Google Flights, Skyscanner, Kayak, Momondo & Airlines")
        btn_compare_sources.clicked.connect(self.open_flight_price_sources)
        f_act_row.addWidget(btn_compare_sources)
        f_act_row.addStretch()
        fc_l.addLayout(f_act_row)

        self.bag_check = QCheckBox(f"Add Overhead Trolley Bag (+{self.pricing_engine.format_money(self.cabin_bag_fee)})")
        self.bag_check.setStyleSheet(f"font-size: 11px; color: {text_col};")
        self.bag_check.toggled.connect(self.on_bag_toggled)
        fc_l.addWidget(self.bag_check)
        layout.addWidget(flight_card)

        # 2. Flight Schedule Extension & Accommodation Card
        hotel_card = QFrame()
        hotel_card.setProperty("class", "cardBox")
        hc2_l = QVBoxLayout(hotel_card)
        hc2_l.setSpacing(6)

        # Title with District
        district_name = self.accom_data.get("district", "City Center")
        self.hotel_title = QLabel(f"<b>Accommodation: {self.nights} Nights</b> ({district_name})")
        hc2_l.addWidget(self.hotel_title)

        # Flight Duration Presets
        f_presets_row = QHBoxLayout()
        f_presets_row.setSpacing(4)
        self.flight_preset_btns = []
        for opt in self.flight_opts:
            p_btn = QPushButton(opt["short_label"])
            p_btn.setProperty("class", "chipBtn")
            p_btn.setStyleSheet(
                "QPushButton { background: #24283b; color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.2); border-radius: 4px; font-size: 10px; font-weight: 600; padding: 3px 6px; } QPushButton:hover { background: #323852; color: #ffffff; border-color: #38bdf8; }"
                if is_dark else
                "QPushButton { background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 4px; font-size: 10px; font-weight: 600; padding: 3px 6px; } QPushButton:hover { background: #e2e8f0; color: #0f172a; }"
            )
            p_btn.clicked.connect(lambda _, o=opt: self.apply_flight_extension(o))
            f_presets_row.addWidget(p_btn)
            self.flight_preset_btns.append(p_btn)
        hc2_l.addLayout(f_presets_row)

        # Flight Date & Game Bonus Hint
        self.dates_hint_lbl = QLabel(f"Active Window: {self.pricing.get('start_date')} to {self.pricing.get('end_date')}")
        self.dates_hint_lbl.setStyleSheet(f"font-size: 10px; color: {sub_col};")
        hc2_l.addWidget(self.dates_hint_lbl)

        # Nights Slider
        ns_row = QHBoxLayout()
        ns_row.addWidget(QLabel("Nights:"))
        self.night_slider = QSlider(Qt.Orientation.Horizontal)
        self.night_slider.setRange(1, 5)
        self.night_slider.setValue(self.nights)
        self.night_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.night_slider.setTickInterval(1)
        self.night_slider.valueChanged.connect(self.on_nights_changed)
        ns_row.addWidget(self.night_slider)

        self.night_lbl = QLabel(f"{self.nights} nights")
        self.night_lbl.setFixedWidth(60)
        self.night_lbl.setStyleSheet(f"font-weight: 700; color: {accent_col};")
        ns_row.addWidget(self.night_lbl)
        hc2_l.addLayout(ns_row)

        # Hotel Quality Radios with curated options
        tier_row = QHBoxLayout()
        self.tier_group = QButtonGroup(self)

        opts = self.accom_data.get("options", [])
        b_name = opts[0]["name"].split("(")[0].strip() if len(opts) > 0 else "Budget Hostel"
        s_name = opts[1]["name"].split("(")[0].strip() if len(opts) > 1 else "Standard City"
        c_name = opts[2]["name"].split("(")[0].strip() if len(opts) > 2 else "Arena Adjacent"

        self.r_budget = QRadioButton(f"Budget (~£{self.budget_rate}/n)")
        self.r_budget.setToolTip(f"{b_name} • {opts[0].get('highlight', '') if len(opts)>0 else ''}")
        self.r_standard = QRadioButton(f"Standard (~£{self.standard_rate}/n)")
        self.r_standard.setToolTip(f"{s_name} • {opts[1].get('highlight', '') if len(opts)>1 else ''}")
        self.r_comfort = QRadioButton(f"Comfort (~£{self.comfort_rate}/n)")
        self.r_comfort.setToolTip(f"{c_name} • {opts[2].get('highlight', '') if len(opts)>2 else ''}")
        self.r_standard.setChecked(True)

        self.tier_group.addButton(self.r_budget, self.budget_rate)
        self.tier_group.addButton(self.r_standard, self.standard_rate)
        self.tier_group.addButton(self.r_comfort, self.comfort_rate)
        self.tier_group.idClicked.connect(self.on_hotel_tier_changed)

        tier_row.addWidget(self.r_budget)
        tier_row.addWidget(self.r_standard)
        tier_row.addWidget(self.r_comfort)
        hc2_l.addLayout(tier_row)

        # One-Click Booking.com link
        h_action_row = QHBoxLayout()
        h_action_row.setSpacing(6)
        city_name = self.pricing.get("hotel_urls", {}).get("city", self.item.get("city", "").split(",")[0])
        book_btn = QPushButton(f"Search Hotels on Booking.com ({city_name})")
        book_btn.setStyleSheet("font-size: 11px; padding: 4px 10px; background-color: #003580; color: #ffffff; border-radius: 4px; font-weight: 600;")
        book_btn.clicked.connect(self.open_booking_portal)
        h_action_row.addWidget(book_btn)
        h_action_row.addStretch()
        hc2_l.addLayout(h_action_row)

        layout.addWidget(hotel_card)

        # 3. Match Ticket & Matchday Concessions
        match_card = QFrame()
        match_card.setProperty("class", "cardBox")
        mc_l = QVBoxLayout(match_card)
        mc_l.setSpacing(6)

        mc_title = QLabel("🏒 <b>Match Ticket & Beer / Food Index:</b>")
        mc_l.addWidget(mc_title)

        t_row = QHBoxLayout()
        self.t_group = QButtonGroup(self)
        self.t_stand_radio = QRadioButton(f"Standing Terrace: {self.pricing_engine.format_money(self.pricing['standing_gbp'])} ({self.pricing['standing_local']})")
        self.t_seat_radio = QRadioButton(f"Lower Bowl Seated: {self.pricing_engine.format_money(self.pricing['seated_gbp'])} ({self.pricing['seated_local']})")
        self.t_stand_radio.setChecked(True)
        self.t_group.addButton(self.t_stand_radio, 1)
        self.t_group.addButton(self.t_seat_radio, 2)
        self.t_group.idClicked.connect(self.on_ticket_type_changed)
        t_row.addWidget(self.t_stand_radio)
        t_row.addWidget(self.t_seat_radio)
        mc_l.addLayout(t_row)

        # Pints per day slider
        p_row = QHBoxLayout()
        p_row.addWidget(QLabel("Matchday Pints / Day:"))
        self.pint_slider = QSlider(Qt.Orientation.Horizontal)
        self.pint_slider.setRange(0, 8)
        self.pint_slider.setValue(4)
        self.pint_slider.setTickInterval(1)
        self.pint_slider.valueChanged.connect(self.on_pints_changed)
        p_row.addWidget(self.pint_slider)

        self.pint_lbl = QLabel("4 pints/day")
        self.pint_lbl.setFixedWidth(75)
        self.pint_lbl.setStyleSheet("font-weight: 700; color: #fbbf24;")
        p_row.addWidget(self.pint_lbl)
        mc_l.addLayout(p_row)
        layout.addWidget(match_card)

        # 4. Live Grand Total & Visual Proportion Bar
        total_card = QFrame()
        total_card.setStyleSheet(f"background-color: {'#1b2e23' if is_dark else '#e8f7ee'}; border: 1px solid {'#235738' if is_dark else '#9adbb3'}; border-radius: 8px; padding: 12px;")
        tc_l = QVBoxLayout(total_card)
        tc_l.setSpacing(6)

        th_row = QHBoxLayout()
        th_lbl = QLabel("<b>ESTIMATED ALL-IN TRIP BUDGET:</b>")
        th_lbl.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {green_col};")
        th_row.addWidget(th_lbl)
        th_row.addStretch()

        self.grand_total_lbl = QLabel("£0")
        self.grand_total_lbl.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {green_col};")
        th_row.addWidget(self.grand_total_lbl)
        tc_l.addLayout(th_row)

        self.breakdown_detail = QLabel("")
        self.breakdown_detail.setStyleSheet(f"font-size: 11px; color: {sub_col};")
        tc_l.addWidget(self.breakdown_detail)

        layout.addWidget(total_card)

        # Buttons
        b_row = QHBoxLayout()
        copy_btn = QPushButton("📋 Copy Budget Summary")
        copy_btn.setStyleSheet(
            f"QPushButton {{ background-color: {'#24283b' if is_dark else '#f1f5f9'}; color: {text_col}; "
            f"border: 1px solid {border_col}; border-radius: 6px; padding: 6px 14px; font-weight: 600; font-size: 11.5px; }} "
            f"QPushButton:hover {{ background-color: {'#323852' if is_dark else '#e2e8f0'}; border-color: {accent_col}; }}"
        )
        copy_btn.clicked.connect(self.copy_summary)
        b_row.addWidget(copy_btn)

        close_btn = QPushButton("Done")
        close_btn.setStyleSheet("background-color: #0078d4; color: #ffffff; font-weight: 600; padding: 6px 14px; border-radius: 6px;")
        close_btn.clicked.connect(self.accept)
        b_row.addWidget(close_btn)
        layout.addLayout(b_row)


    def apply_flight_extension(self, opt):
        self.active_extension_key = opt["key"]
        self.night_slider.setValue(opt["nights"])
        dates_txt = f"Active Window: <b>{opt['dates_display']}</b> ({opt['nights']} Nights)"
        if opt.get("unlocked_game"):
            dates_txt += f" — <i>🏒 {opt['unlocked_game']}</i>"
        self.dates_hint_lbl.setText(dates_txt)
        # Re-fetch portal URLs for updated dates
        self.pricing = self.pricing_engine.get_trip_pricing(
            self.item,
            start_date_override=opt["start_date"],
            end_date_override=opt["end_date"]
        )
        self.recalculate()

    def open_booking_portal(self):
        hotel_urls = self.pricing.get("hotel_urls") or self.pricing_engine.build_hotel_portal_urls(
            self.item.get("city", "Europe"),
            self.pricing.get("start_date", "2026-11-20"),
            self.pricing.get("end_date", "2026-11-22")
        )
        url = hotel_urls.get("booking")
        if url:
            webbrowser.open(url)

    def on_bag_toggled(self, checked):
        self.include_cabin_bag = checked
        self.recalculate()

    def on_nights_changed(self, val):
        self.nights = val
        self.night_lbl.setText(f"{val} night{'s' if val > 1 else ''}")
        self.hotel_title.setText(f"<b>Accommodation: {val} Night{'s' if val > 1 else ''}</b>")
        self.recalculate()

    def on_hotel_tier_changed(self, rate):
        self.hotel_rate_per_night = rate
        self.recalculate()

    def on_ticket_type_changed(self, btn_id):
        self.ticket_type = "standing" if btn_id == 1 else "seated"
        self.recalculate()

    def on_pints_changed(self, val):
        self.pints_per_day = val
        self.pint_lbl.setText(f"{val} pints/day")
        self.recalculate()

    def recalculate(self):
        has_flight = self.pricing.get("flight_gbp") is not None
        flight_base = self.pricing.get("flight_gbp") or 0
        bag_fee = self.cabin_bag_fee if (self.include_cabin_bag and has_flight) else 0
        f_cost = flight_base + bag_fee
        h_cost = self.nights * self.hotel_rate_per_night
        t_cost = self.pricing.get("standing_gbp", 18) if self.ticket_type == "standing" else self.pricing.get("seated_gbp", 35)
        p_cost = int(round(self.nights * self.pints_per_day * self.pint_price))
        food_cost = int(round(self.nights * 12))
        trans_cost = self.transit_cost

        ground_total = h_cost + t_cost + p_cost + food_cost + trans_cost
        total = (f_cost + ground_total) if has_flight else ground_total

        self.current_calc = {
            "flight": f_cost if has_flight else None,
            "hotel": h_cost,
            "ticket": t_cost,
            "beers": p_cost,
            "food": food_cost,
            "transit": trans_cost,
            "total": total,
            "has_flight": has_flight
        }

        if has_flight:
            self.grand_total_lbl.setText(self.pricing_engine.format_money(total))
            if self.pricing.get("is_api"):
                src_short = "Amadeus GDS"
            elif "google" in (self.pricing.get("source") or "").lower():
                src_short = "Google Flights"
            elif self.pricing.get("is_live"):
                src_short = "Live Cache"
            else:
                src_short = "Live Scrape"
            f_str = f"{self.pricing_engine.format_money(f_cost)} [{src_short}]"
        else:
            self.grand_total_lbl.setText(f"{self.pricing_engine.format_money(total)} (Ground Only)")
            f_str = "Unquoted"

        h_str = f"{self.pricing_engine.format_money(h_cost)} [Booking.com]"
        t_str = f"{self.pricing_engine.format_money(t_cost)} [Club Tariff]"
        b_str = self.pricing_engine.format_money(p_cost + food_cost)
        tr_str = self.pricing_engine.format_money(trans_cost)

        self.breakdown_detail.setText(
            f"Flights: {f_str} • Hotel ({self.nights}n): {h_str} • Match Ticket: {t_str} • Food & Beer: {b_str} • Transit: {tr_str}"
        )

    def open_flight_price_sources(self):
        try:
            from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
            origin = self.pricing.get("origin") or self.pricing_engine.config.get("origin", "BRS")
            gw = self.pricing.get("out_airport") or self.item.get("out_airport", "BER")
            ret_gw = self.pricing.get("ret_airport") or self.item.get("ret_airport", gw)
            city = self.item.get("city", "European City")
            country = self.item.get("country", "")
            s_date = self.item.get("start_date") or self.pricing.get("start_date", "2026-11-20")
            e_date = self.item.get("end_date") or self.pricing.get("end_date", "2026-11-22")
            price_gbp = self.pricing.get("flight_gbp", 0)
            is_live = bool(self.pricing.get("is_live"))
            carriers = self.item.get("flights") or ""
            flight_time = self.pricing.get("flight_time") or ""

            dlg = FlightPriceSourcesDialog(
                origin=origin,
                gateway=gw,
                ret_gateway=ret_gw,
                start_date=s_date,
                end_date=e_date,
                country_name=country,
                city_name=city,
                price_gbp=price_gbp,
                pricing_engine=self.pricing_engine,
                is_live=is_live,
                airlines=carriers,
                flight_time=flight_time,
                is_dark=self.pricing_engine.config.get("theme", "dark") == "dark",
                on_price_updated=self.on_flight_price_reloaded,
                parent=self
            )
            dlg.exec()
        except Exception as e:
            import logging
            logging.error(f"Failed to open price sources dialog from budget dialog: {e}", exc_info=True)

    def on_flight_price_reloaded(self, new_price_gbp):
        if not new_price_gbp:
            return
        self.pricing["flight_gbp"] = new_price_gbp
        self.pricing["is_live"] = True
        self.pricing["source"] = f"Live Google Flights @ £{new_price_gbp}"
        if hasattr(self, "f_prov_lbl"):
            self.f_prov_lbl.setText(f"🔵 <b>Price Source:</b> Live Google Flights (£{new_price_gbp}) • <i>Verified Just Now</i>")
        self.recalculate()

    def copy_summary(self):
        c = self.current_calc
        f_val = f"{self.pricing_engine.format_money(c['flight'])} [{self.pricing.get('source', 'Live Google Flights')}]" if c.get('flight') is not None else "Unquoted"
        text = (
            f"🏒 {self.item.get('title')} — Weekend Budget Estimate\n"
            f"Total All-In: {self.pricing_engine.format_money(c['total'])}\n"
            f"• Flights: {f_val}\n"
            f"• Hotel ({self.nights} nights): {self.pricing_engine.format_money(c['hotel'])} [Booking.com Index]\n"
            f"• Match Ticket ({self.ticket_type}): {self.pricing_engine.format_money(c['ticket'])} [Club Official Tariff]\n"
            f"• Food & Beer: {self.pricing_engine.format_money(c['beers'] + c['food'])}\n"
            f"• Local Transit: {self.pricing_engine.format_money(c['transit'])}\n"
        )
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, "Copied!", "Budget estimate summary copied to clipboard!")

