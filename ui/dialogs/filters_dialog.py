# -*- coding: utf-8 -*-
"""Advanced Filter Dialog / Sheet for EU Hockey Weekend Radar.
Provides focused controls for budget slider, double-headers, baggage, and strategies.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSlider, QCheckBox, QComboBox, QScrollArea, QWidget
)

class FiltersDialog(QDialog):
    filters_changed = pyqtSignal()
    reset_requested = pyqtSignal()

    def __init__(self, filter_bar, pricing_engine, parent=None):
        super().__init__(parent)
        self.filter_bar = filter_bar
        self.pricing_engine = pricing_engine
        self.setWindowTitle("Filter & Fine-Tune Away Trips")
        self.setMinimumSize(460, 480)
        self.resize(480, 520)
        self.init_ui()

    def init_ui(self):
        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        if is_dark:
            dialog_bg = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1d2b, stop:1 #12131e)"
            card_bg = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #222638, stop:1 #181b28)"
            text_col = "#ffffff"
            border_col = "rgba(255, 255, 255, 0.08)"
            title_col = "#60cdff"
        else:
            dialog_bg = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #f8fafc)"
            card_bg = "#ffffff"
            text_col = "#0f172a"
            border_col = "#e2e8f0"
            title_col = "#0078d4"

        self.setStyleSheet(f"""
            QDialog {{
                background: {dialog_bg};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QFrame.filterSection {{
                background: {card_bg};
                border: 1px solid {border_col};
                border-radius: 10px;
                padding: 12px;
                margin-bottom: 8px;
            }}
            QLabel.sectionTitle {{
                font-size: 13px;
                font-weight: 700;
                color: {title_col};
                margin-bottom: 6px;
            }}
            QLabel {{
                color: {text_col};
            }}
            QCheckBox {{
                color: {text_col};
                font-size: 12px;
                spacing: 6px;
            }}
            QPushButton {{
                background-color: {'#24283b' if is_dark else '#f1f5f9'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 5px 12px;
                font-size: 11.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {'#323852' if is_dark else '#e2e8f0'};
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_content = QWidget()

        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(2, 2, 6, 2)
        layout.setSpacing(10)

        # 1. Budget Slider Section
        b_frame = QFrame()
        b_frame.setProperty("class", "filterSection")
        b_l = QVBoxLayout(b_frame)
        b_l.setSpacing(8)

        b_hdr = QHBoxLayout()
        b_title = QLabel("Maximum Total Weekend Budget")
        b_title.setProperty("class", "sectionTitle")
        b_title.setWordWrap(True)
        b_hdr.addWidget(b_title)
        b_hdr.addStretch()

        display_budget = "Any / £2,500+" if self.filter_bar.max_budget >= 2500 else f"£{self.filter_bar.max_budget}"
        self.budget_val_lbl = QLabel(display_budget)
        self.budget_val_lbl.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {'#34d399' if is_dark else '#059669'};")
        b_hdr.addWidget(self.budget_val_lbl)
        b_l.addLayout(b_hdr)

        self.budget_slider = QSlider(Qt.Orientation.Horizontal)
        self.budget_slider.setRange(80, 2500)
        self.budget_slider.setSingleStep(50)
        self.budget_slider.setValue(self.filter_bar.max_budget)
        self.budget_slider.valueChanged.connect(self.on_slider_changed)
        b_l.addWidget(self.budget_slider)

        sub_lbl = QLabel("Includes flights, match tickets, 2 hotel nights, airport transfers & beer.")
        sub_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        sub_lbl.setWordWrap(True)
        b_l.addWidget(sub_lbl)
        layout.addWidget(b_frame)

        # 2. Match & Trip Preferences
        p_frame = QFrame()
        p_frame.setProperty("class", "filterSection")
        p_l = QVBoxLayout(p_frame)
        p_l.setSpacing(8)

        p_title = QLabel("Groundhopper Trip Patterns")
        p_title.setProperty("class", "sectionTitle")
        p_l.addWidget(p_title)

        # Double-headers checkbox
        self.dh_cb = QCheckBox("Double-Header Only (2+ games in one weekend)")
        self.dh_cb.setChecked(self.filter_bar.double_header_only)
        self.dh_cb.toggled.connect(self.on_dh_toggled)
        p_l.addWidget(self.dh_cb)

        # Hockey League Selection inside sheet
        league_row = QHBoxLayout()
        league_row.addWidget(QLabel("Hockey League:"))
        self.sheet_league_combo = QComboBox()
        for i in range(self.filter_bar.league_combo.count()):
            self.sheet_league_combo.addItem(
                self.filter_bar.league_combo.itemText(i),
                self.filter_bar.league_combo.itemData(i)
            )
        self.sheet_league_combo.setCurrentIndex(self.filter_bar.league_combo.currentIndex())
        self.sheet_league_combo.currentIndexChanged.connect(self.on_league_changed)
        league_row.addWidget(self.sheet_league_combo, 2)
        p_l.addLayout(league_row)

        # Flight Strategy Dropdown inside sheet
        strat_row = QHBoxLayout()
        strat_row.addWidget(QLabel("Travel Strategy:"))
        self.sheet_strat_combo = QComboBox()
        for i in range(self.filter_bar.strategy_combo.count()):
            self.sheet_strat_combo.addItem(
                self.filter_bar.strategy_combo.itemText(i),
                self.filter_bar.strategy_combo.itemData(i)
            )
        self.sheet_strat_combo.setCurrentIndex(self.filter_bar.strategy_combo.currentIndex())
        self.sheet_strat_combo.currentIndexChanged.connect(self.on_strat_changed)
        strat_row.addWidget(self.sheet_strat_combo, 2)
        p_l.addLayout(strat_row)

        layout.addStretch()
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll, 1)

        # 3. Action Buttons (Apply & Reset)
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 4, 0, 0)
        btn_row.setSpacing(8)

        reset_btn = QPushButton("Reset All Filters")
        reset_btn.setProperty("class", "secondaryBtn")
        reset_btn.setMinimumHeight(32)
        reset_btn.clicked.connect(self.on_reset)
        btn_row.addWidget(reset_btn)

        btn_row.addStretch()

        done_btn = QPushButton("Done")
        done_btn.setProperty("class", "primaryBtn")
        done_btn.setMinimumHeight(32)
        done_btn.setMinimumWidth(85)
        done_btn.setDefault(True)
        done_btn.clicked.connect(self.accept)
        btn_row.addWidget(done_btn)

        main_layout.addLayout(btn_row)

    def on_slider_changed(self, val):
        if val >= 2500:
            self.budget_val_lbl.setText("Any / £2,500+")
        else:
            self.budget_val_lbl.setText(f"£{val}")
        self.filter_bar.budget_box.setValue(val)
        self.filter_bar.max_budget = val
        self.filter_bar.filters_changed.emit()

    def on_dh_toggled(self, checked):
        self.filter_bar.dh_pill.setChecked(checked)
        self.filter_bar.double_header_only = checked
        self.filter_bar.filters_changed.emit()

    def on_league_changed(self, idx):
        self.filter_bar.league_combo.setCurrentIndex(idx)

    def on_strat_changed(self, idx):
        self.filter_bar.strategy_combo.setCurrentIndex(idx)

    def on_reset(self):
        self.filter_bar.reset_all()
        self.budget_slider.setValue(self.filter_bar.max_budget)
        display_budget = "Any / £2,500+" if self.filter_bar.max_budget >= 2500 else f"£{self.filter_bar.max_budget}"
        self.budget_val_lbl.setText(display_budget)
        self.dh_cb.setChecked(False)
        self.sheet_league_combo.setCurrentIndex(0)
        self.sheet_strat_combo.setCurrentIndex(0)

