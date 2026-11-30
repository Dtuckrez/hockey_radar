# -*- coding: utf-8 -*-
"""Groundhopper Passport View Component.
Displays visited arena statistics, groundhopper match stamps, and check-in history.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea
)
from core.passport_engine import GroundhopperPassport

class PassportView(QWidget):
    def __init__(self, passport_engine=None, parent=None):
        super().__init__(parent)
        self.passport = passport_engine or GroundhopperPassport()
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(8)
        self.render_view()

    def set_theme(self, is_dark=None):
        self.render_view()

    def render_view(self):
        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        is_dark = getattr(self.parent(), "is_dark", True) if self.parent() else True
        stats = self.passport.get_stats()

        # 1. Statistics Cards Ribbon
        stat_frame = QFrame()
        stat_frame.setProperty("class", "infoBarSuccess")
        sf_l = QHBoxLayout(stat_frame)
        sf_l.setContentsMargins(12, 10, 12, 10)

        metrics = [
            ("Matches Logged", str(stats["total_games"]), "#6ccb88"),
            ("Unique Arenas", str(stats["unique_arenas"]), "#60cdff"),
            ("Countries Visited", str(stats["unique_countries"]), "#fbbf24"),
            ("⭐ Average Rating", f"{stats['avg_rating']} / 5", "#a78bfa")
        ]

        for title, val, col in metrics:
            col_l = QVBoxLayout()
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#94a3b8' if is_dark else '#64748b'};")
            col_l.addWidget(t_lbl)

            v_lbl = QLabel(val)
            v_lbl.setStyleSheet(f"font-size: 22px; font-weight: 800; color: {col};")
            col_l.addWidget(v_lbl)
            sf_l.addLayout(col_l)

        self.layout.addWidget(stat_frame)

        # 2. Entries Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(scroll, base_step=75)
        container = QWidget()
        l = QVBoxLayout(container)
        l.setContentsMargins(0, 0, 4, 0)
        l.setSpacing(7)

        if not stats["visits"]:
            empty = QLabel("No games logged yet! Open any trip guide and click 'Passport Check-In' to log your groundhopping journey.")
            empty.setStyleSheet(f"color: {'#94a3b8' if is_dark else '#64748b'}; font-size: 12px; padding: 40px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.addWidget(empty)
        else:
            for v in stats["visits"]:
                card = QFrame()
                card.setProperty("class", "fluentCard")
                cl = QVBoxLayout(card)
                cl.setContentsMargins(12, 10, 12, 10)
                cl.setSpacing(4)

                t_row = QHBoxLayout()
                m_title = QLabel(f"<b>{v.get('matchup')}</b>")
                m_title.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {'#ffffff' if is_dark else '#0f172a'};")
                t_row.addWidget(m_title)
                t_row.addStretch()

                stars = QLabel("★" * v.get("rating", 5))
                stars.setStyleSheet("color: #fbbf24; font-size: 13px;")
                t_row.addWidget(stars)
                cl.addLayout(t_row)

                sub = QLabel(f"{v.get('arena')} ({v.get('city')}, {v.get('country')}) • {v.get('date')} • Final Score: {v.get('score')}")
                sub.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
                cl.addWidget(sub)

                if v.get("notes"):
                    notes_lbl = QLabel(f"\"{v.get('notes')}\"")
                    notes_lbl.setStyleSheet(f"font-size: 11px; font-style: italic; color: {'#cbd5e1' if is_dark else '#334155'};")
                    notes_lbl.setWordWrap(True)
                    cl.addWidget(notes_lbl)

                del_btn = QPushButton("Remove Entry")
                del_btn.setFixedWidth(100)
                del_btn.setProperty("class", "secondaryBtn")
                del_btn.clicked.connect(lambda _, tid=v.get("trip_id"): self.remove_entry(tid))
                cl.addWidget(del_btn)

                l.addWidget(card)

        l.addStretch()
        scroll.setWidget(container)
        self.layout.addWidget(scroll)

    def remove_entry(self, trip_id):
        self.passport.remove_visit(trip_id)
        self.render_view()

