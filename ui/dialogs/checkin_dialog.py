# -*- coding: utf-8 -*-
"""Check-In Dialog for Groundhopper Passport.
Allows fans to log attended matchdays with atmosphere ratings, scores, and personal trip notes.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QComboBox, QMessageBox, QScrollArea, QWidget
)

class CheckInDialog(QDialog):
    visit_logged = pyqtSignal()
    visit_saved = pyqtSignal(str)

    def __init__(self, item, passport, parent=None):
        super().__init__(parent)
        self.item = item
        self.passport = passport
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(f"Passport Check-In • {self.item.get('arena', 'Arena')}")
        self.setMinimumSize(420, 460)
        self.resize(480, 500)
        is_dark = getattr(self.parent(), "is_dark", True) if self.parent() else True

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setObjectName("checkinScroll")
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_widget = QWidget()
        layout = QVBoxLayout(scroll_widget)
        layout.setSpacing(10)
        layout.setContentsMargins(4, 4, 8, 4)

        header = QLabel(f"<b>{self.item.get('matchup', self.item.get('title'))}</b>")
        header.setStyleSheet(f"font-size: 14px; color: {'#ffffff' if is_dark else '#0f172a'};")
        header.setWordWrap(True)
        layout.addWidget(header)

        sub = QLabel(f"{self.item.get('arena')} • {self.item.get('city')}, {self.item.get('country')}")
        sub.setStyleSheet("font-size: 12px; color: #888888;")
        sub.setWordWrap(True)
        layout.addWidget(sub)

        # Rating
        r_box = QHBoxLayout()
        r_box.addWidget(QLabel("Atmosphere Rating:"))
        self.rating_combo = QComboBox()
        for i in range(5, 0, -1):
            self.rating_combo.addItem(f"{'★' * i} ({i}/5)", i)
        r_box.addWidget(self.rating_combo)
        layout.addLayout(r_box)

        # Final score
        s_box = QHBoxLayout()
        s_box.addWidget(QLabel("Final Score:"))
        self.score_edit = QLineEdit("4 - 2")
        s_box.addWidget(self.score_edit)
        layout.addLayout(s_box)

        # Notes
        layout.addWidget(QLabel("Groundhopper Notes / Chants:"))
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Standing in the terrace was electric, great local beer and pre-game fan march...")
        self.notes_edit.setMinimumHeight(75)
        self.notes_edit.setMaximumHeight(110)
        layout.addWidget(self.notes_edit)

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)

        # Action Buttons Dock (Always visible, never clipped)
        b_row = QHBoxLayout()
        b_row.setContentsMargins(0, 4, 0, 0)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setProperty("class", "secondaryBtn")
        cancel_btn.setMinimumHeight(32)
        cancel_btn.clicked.connect(self.reject)
        b_row.addWidget(cancel_btn)

        save_btn = QPushButton("Stamp Passport")
        save_btn.setProperty("class", "primaryBtn")
        save_btn.setMinimumHeight(32)
        save_btn.clicked.connect(self.save_checkin)
        b_row.addWidget(save_btn)
        main_layout.addLayout(b_row)

    def save_checkin(self):
        rating = self.rating_combo.currentData()
        score = self.score_edit.text().strip()
        notes = self.notes_edit.toPlainText().strip()
        trip_id = self.item.get("id")

        self.passport.log_visit(
            trip_id=trip_id,
            matchup=self.item.get("matchup", self.item.get("title")),
            arena=self.item.get("arena", "Arena"),
            city=self.item.get("city", "Europe"),
            country=self.item.get("country", "Europe"),
            date_str=self.item.get("start_date", "2026-11-20"),
            rating=rating,
            score=score,
            notes=notes
        )
        self.visit_logged.emit()
        self.visit_saved.emit(str(trip_id))
        self.accept()
        QMessageBox.information(self, "Checked In!", "Match officially stamped into your Groundhopper Passport! 🛂")

