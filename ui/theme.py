# -*- coding: utf-8 -*-
"""Design System and Stylesheets for EU Hockey Weekend Radar.
Provides warm, human-crafted tactile styles, subtle gradient fades,
arena scoreboard telemetry, and European hockey groundhopper identity trims.
"""

DARK_THEME = """
QMainWindow, QWidget#rootContainer, QDialog {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #141724,
        stop:0.35 #0f111a,
        stop:1 #090a10);
    color: #f8fafc;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', -apple-system, sans-serif;
    font-size: 13px;
}

/* Top Navigation Bar */
QFrame#topNavFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1f2334,
        stop:1 #131520);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 0px;
}

QLabel#brandTitle {
    font-size: 14px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 0.8px;
}

QLabel#brandSubtitle {
    font-size: 11px;
    color: #94a3b8;
    font-weight: 500;
}

QFrame#navTabsFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #171926,
        stop:1 #0f101a);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 9px;
    padding: 2px;
}

QPushButton#topNavBtn {
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11.5px;
    font-weight: 600;
    color: #94a3b8;
}

QPushButton#topNavBtn:hover {
    background-color: rgba(255, 255, 255, 0.06);
    color: #f1f5f9;
}

QPushButton#topNavBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0284c7,
        stop:1 #0369a1);
    color: #ffffff;
    font-weight: 700;
}

/* Pill Combos & Buttons */
QComboBox#pillCombo, QPushButton#pillBtn, QPushButton#iconBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #24283b,
        stop:1 #1a1c2a);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 7px;
    padding: 4px 11px;
    font-size: 12px;
    color: #f1f5f9;
}

QComboBox#pillCombo:hover, QPushButton#pillBtn:hover, QPushButton#iconBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2d3249,
        stop:1 #202334);
    border-color: #60cdff;
    color: #ffffff;
}

QComboBox#pillCombo::drop-down {
    border: none;
    width: 16px;
}

QPushButton#rouletteBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f59e0b,
        stop:1 #d97706);
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
    border: 1px solid #fbbf24;
    border-radius: 7px;
    padding: 5px 13px;
}

QPushButton#rouletteBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #fbbf24,
        stop:1 #f59e0b);
}

/* 1-Row Smart Pill Filter Bar */
QFrame#filterBarFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1d2030,
        stop:1 #141622);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
}

QLineEdit#searchBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:1 #181b28);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 7px;
    padding: 6px 12px;
    color: #ffffff;
    font-size: 12px;
}

QLineEdit#searchBox:focus {
    border-color: #60cdff;
    background-color: #262a3e;
}

/* Modern Card Grid Tile (Tactile Elevation & Fades) */
QScrollArea, QScrollArea#cardsScroll {
    background: transparent;
    border: none;
}

QScrollArea > QWidget, QScrollArea > QWidget > QWidget {
    background: transparent;
}

QFrame#fixtureCard, QFrame.modernTile {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:0.35 #1a1d2a,
        stop:1 #13141f);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 14px;
}

QFrame#fixtureCard:hover, QFrame.modernTile:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #292f46,
        stop:0.35 #202436,
        stop:1 #171926);
    border: 1px solid rgba(56, 189, 248, 0.45);
}

QLabel#leagueTag {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(96, 205, 255, 0.22),
        stop:1 rgba(2, 132, 199, 0.10));
    border: 1px solid rgba(96, 205, 255, 0.35);
    color: #60cdff;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#dhBadge {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(239, 68, 68, 0.26),
        stop:1 rgba(185, 28, 28, 0.12));
    border: 1px solid rgba(248, 113, 113, 0.45);
    color: #f87171;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 700;
}

QLabel#priceTag {
    color: #34d399;
    font-size: 12px;
    font-weight: 800;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(16, 185, 129, 0.24),
        stop:1 rgba(5, 150, 105, 0.08));
    border: 1px solid rgba(16, 185, 129, 0.40);
    padding: 4px 10px;
    border-radius: 6px;
}

QLabel#priceTag:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(16, 185, 129, 0.42),
        stop:1 rgba(5, 150, 105, 0.22));
    border: 1px solid rgba(52, 211, 153, 0.80);
}

QPushButton#starBtn {
    background-color: transparent;
    border: none;
    font-size: 16px;
    color: #f59e0b;
    padding: 0 4px;
}

QPushButton#starBtn:hover {
    color: #fbbf24;
}

QLabel#matchupTitle {
    font-size: 15px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 3px;
    margin-bottom: 2px;
}

QLabel#arenaSubtitle {
    font-size: 12px;
    color: #94a3b8;
}

QLabel#routeSummary {
    font-size: 11px;
    color: #64748b;
    margin-top: 2px;
    margin-bottom: 4px;
}

/* Enamel Chips with Authentic Sports & Culture Lighting */
QLabel#intelChip {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #272a3a,
        stop:1 #1c1e2a);
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#beerChip {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(245, 158, 11, 0.24),
        stop:1 rgba(217, 119, 6, 0.08));
    border: 1px solid rgba(245, 158, 11, 0.40);
    color: #fbbf24;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#atmosChip {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(244, 63, 94, 0.22),
        stop:1 rgba(225, 29, 72, 0.08));
    border: 1px solid rgba(251, 113, 133, 0.40);
    color: #fda4af;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipGreen {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(34, 197, 94, 0.24),
        stop:1 rgba(22, 163, 74, 0.08));
    border: 1px solid rgba(74, 222, 128, 0.40);
    color: #4ade80;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipBlue {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(59, 130, 246, 0.24),
        stop:1 rgba(37, 99, 235, 0.08));
    border: 1px solid rgba(96, 165, 250, 0.40);
    color: #60a5fa;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipPurple {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(168, 85, 247, 0.24),
        stop:1 rgba(147, 51, 234, 0.08));
    border: 1px solid rgba(192, 132, 252, 0.40);
    color: #c084fc;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

/* Base PushButtons */
QPushButton {
    background-color: #24283b;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11.5px;
    font-weight: 600;
    color: #f1f5f9;
}

QPushButton:hover {
    background-color: #2e334a;
    border-color: #38bdf8;
    color: #ffffff;
}

QPushButton:pressed {
    background-color: #1a1d2c;
    color: #e2e8f0;
}

QPushButton:disabled {
    background-color: rgba(255, 255, 255, 0.04);
    border-color: rgba(255, 255, 255, 0.06);
    color: #64748b;
}

/* Action Buttons */
QPushButton.primaryBtn, QPushButton[class="primaryBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0284c7,
        stop:1 #0369a1);
    color: #ffffff;
    border: 1px solid #38bdf8;
    border-radius: 7px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
}

QPushButton.primaryBtn:hover, QPushButton[class="primaryBtn"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0ea5e9,
        stop:1 #0284c7);
    border-color: #7dd3fc;
}

QPushButton.primaryBtn:pressed, QPushButton[class="primaryBtn"]:pressed {
    background-color: #0369a1;
}

QPushButton.secondaryBtn, QPushButton[class="secondaryBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #25293b,
        stop:1 #1c1e2b);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 7px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 600;
    color: #f1f5f9;
}

QPushButton.secondaryBtn:hover, QPushButton[class="secondaryBtn"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #31364d,
        stop:1 #242738);
    border-color: rgba(255, 255, 255, 0.28);
    color: #ffffff;
}

/* Arena Scoreboard Telemetry Ribbon */
QFrame.heroRibbon, QFrame#heroRibbonFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1a1c29,
        stop:1 #12131d);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 4px 8px;
}

QFrame.heroTile {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222538,
        stop:1 #171926);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 4px 8px;
}

QFrame.heroTile:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2a2e46,
        stop:1 #1e2030);
    border-color: rgba(96, 205, 255, 0.40);
}

QFrame.heroTile[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1e3a5f,
        stop:1 #162438);
    border: 1.5px solid #38bdf8;
}

QLabel#heroTileTitle {
    font-size: 9px;
    font-weight: 700;
    color: #94a3b8;
    letter-spacing: 0.6px;
}

QLabel#heroTileValCyan {
    font-size: 13px;
    font-weight: 800;
    color: #60cdff;
}

QLabel#heroTileValGreen {
    font-size: 13px;
    font-weight: 800;
    color: #34d399;
}

QLabel#heroTileValAmber {
    font-size: 13px;
    font-weight: 800;
    color: #fbbf24;
}

QLabel#heroTileValPurple {
    font-size: 13px;
    font-weight: 800;
    color: #c084fc;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 8px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #333342;
    min-height: 25px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #48485c;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Sub-Tabs (Trip Guide) */
QPushButton.subTab {
    background-color: transparent;
    color: #94a3b8;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton.subTab:hover {
    background-color: #242432;
    color: #ffffff;
}

QPushButton.subTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0284c7,
        stop:1 #0369a1);
    color: #ffffff;
    font-weight: 700;
}

/* Groundhopper Dossier & Shared Cards */
QFrame.fluentCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:0.4 #1a1d2a,
        stop:1 #141520);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
}

QFrame.infoBarSuccess {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(16, 185, 129, 0.20),
        stop:1 rgba(5, 150, 105, 0.08));
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 10px;
}

QFrame.infoBarBreak {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(245, 158, 11, 0.20),
        stop:1 rgba(217, 119, 6, 0.08));
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 10px;
}

QPushButton.chipBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #25293b,
        stop:1 #1c1e2b);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
    color: #e2e8f0;
}

QPushButton.chipBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #31364d,
        stop:1 #242738);
    border-color: #60cdff;
    color: #ffffff;
}

/* Puck Drop Roulette Modal Styling */
QFrame.rouletteCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:1 #171926);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
}

QFrame.jackpotFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(245, 158, 11, 0.24),
        stop:0.5 rgba(217, 119, 6, 0.12),
        stop:1 rgba(180, 83, 9, 0.05));
    border: 1px solid rgba(245, 158, 11, 0.45);
    border-radius: 12px;
}

QPushButton.spinBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f59e0b,
        stop:1 #d97706);
    color: #ffffff;
    font-size: 13px;
    font-weight: 800;
    border: 1px solid #fbbf24;
    border-radius: 8px;
    padding: 8px 18px;
}

QPushButton.spinBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #fbbf24,
        stop:1 #f59e0b);
}

/* Dialog Labels & Tooltips */
QDialog QLabel {
    color: #f8fafc;
}

QToolTip {
    background-color: #1e2230;
    color: #f8fafc;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 11px;
}

/* General Dropdowns & Inputs */
QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #24283b,
        stop:1 #1a1c2a);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 7px;
    padding: 4px 11px;
    font-size: 12px;
    color: #f1f5f9;
}

QComboBox:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2d3249,
        stop:1 #202334);
    border-color: #60cdff;
    color: #ffffff;
}

QComboBox::drop-down {
    border: none;
    width: 16px;
}

QComboBox QAbstractItemView {
    background-color: #1e2230;
    color: #f8fafc;
    selection-background-color: #0284c7;
    selection-color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 4px;
}

QCheckBox, QRadioButton {
    color: #f1f5f9;
    spacing: 6px;
    font-size: 12px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 15px;
    height: 15px;
}

QCheckBox::indicator:unchecked, QRadioButton::indicator:unchecked {
    border: 1px solid rgba(255, 255, 255, 0.25);
    background: #1a1d2c;
    border-radius: 3px;
}

QRadioButton::indicator:unchecked {
    border-radius: 8px;
}

QCheckBox::indicator:checked, QRadioButton::indicator:checked {
    border: 1px solid #0284c7;
    background: #0284c7;
    border-radius: 3px;
}

QRadioButton::indicator:checked {
    border-radius: 8px;
}

QCheckBox:disabled, QRadioButton:disabled {
    color: #64748b;
}

QTableWidget, QTableView {
    background-color: #141724;
    color: #f8fafc;
    gridline-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
}

QTableWidget::item, QTableView::item {
    color: #f8fafc;
    padding: 4px 6px;
}

QTableWidget::item:selected, QTableView::item:selected {
    background-color: #0284c7;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #1e2230;
    color: #f1f5f9;
    padding: 4px 8px;
    font-weight: 600;
    border: none;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

QLineEdit, QSpinBox, QTextEdit {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:1 #181b28);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    padding: 5px 10px;
    color: #ffffff;
    font-size: 12px;
}

QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {
    border-color: #60cdff;
}

QDateEdit {
    background: #181c2b;
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 6px;
    padding: 0px 4px 0px 8px;
    color: #ffffff;
    font-size: 12px;
    font-weight: 600;
    min-height: 28px;
}

QDateEdit:hover {
    border-color: #38bdf8;
}

QDateEdit:focus {
    border: 1.5px solid #38bdf8;
    background: #141724;
}

QDateEdit QLineEdit {
    color: #ffffff;
    background: transparent;
    border: none;
    padding: 0px;
    margin: 0px;
    font-size: 12px;
    font-weight: 600;
}

QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid rgba(255, 255, 255, 0.15);
    border-top-right-radius: 5px;
    border-bottom-right-radius: 5px;
    background: rgba(255, 255, 255, 0.06);
}

QDateEdit::drop-down:hover {
    background: rgba(56, 189, 248, 0.25);
}

QCalendarWidget QWidget#qt_datetimedit_calendar {
    background: #121420;
    border: 1px solid #38bdf8;
    border-radius: 8px;
}

QCalendarWidget QToolButton {
    color: #ffffff;
    background-color: #1e2233;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 4px;
    margin: 2px;
    padding: 3px 6px;
    font-weight: bold;
    font-size: 11px;
}

QCalendarWidget QToolButton:hover {
    background-color: #0284c7;
    color: #ffffff;
}

QCalendarWidget QMenu {
    background-color: #161826;
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

QCalendarWidget QSpinBox {
    background: #1e2233;
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 4px;
    padding: 2px;
}

QCalendarWidget QAbstractItemView:enabled {
    background-color: #151824;
    color: #e2e8f0;
    selection-background-color: #0284c7;
    selection-color: #ffffff;
    font-size: 11px;
}

QCalendarWidget QAbstractItemView:disabled {
    color: #64748b;
}

/* Modal Dialog Cards & Airport Matrix Tiles */
QFrame.cardBox, QFrame.filterSection, QFrame.airportCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:0.4 #1a1d2a,
        stop:1 #141520);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
}

QFrame.cardBox:hover, QFrame.airportCard:hover {
    border-color: rgba(96, 205, 255, 0.40);
}

QFrame.activeAirportCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1e3a5f,
        stop:1 #162438);
    border: 2px solid #38bdf8;
    border-radius: 10px;
}

/* Action Button Aliases */
QPushButton.fluentPrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0284c7,
        stop:1 #0369a1);
    color: #ffffff;
    border: 1px solid #38bdf8;
    border-radius: 7px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
}

QPushButton.fluentPrimaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0ea5e9,
        stop:1 #0284c7);
    border-color: #7dd3fc;
}

QPushButton.fluentSecondaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #25293b,
        stop:1 #1c1e2b);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 7px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 600;
    color: #f1f5f9;
}

QPushButton.fluentSecondaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #31364d,
        stop:1 #242738);
    border-color: rgba(255, 255, 255, 0.22);
    color: #ffffff;
}

/* Horizontal Scrollbars */
QScrollBar:horizontal {
    border: none;
    background: transparent;
    height: 8px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background: #333342;
    min-width: 25px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal:hover {
    background: #48485c;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Horizontal Sliders */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #24283b;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #0284c7;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #38bdf8;
    border: 1px solid #0284c7;
    width: 14px;
    margin-top: -4px;
    margin-bottom: -4px;
    border-radius: 7px;
}

QSlider::handle:horizontal:hover {
    background: #7dd3fc;
}

/* SpinBox Buttons & Arrows (prevents native white bevels) */
QSpinBox::up-button, QSpinBox::down-button {
    background: #24283b;
    border: none;
    width: 16px;
    border-radius: 3px;
}

QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background: #38bdf8;
}

QSpinBox::up-arrow, QSpinBox::down-arrow {
    width: 0px;
    height: 0px;
}

/* Splitters */
QSplitter::handle {
    background: rgba(255, 255, 255, 0.08);
}

QSplitter::handle:hover {
    background: #38bdf8;
}

/* Menus & Popups */
QMenu {
    background-color: #1e2230;
    color: #f8fafc;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 4px;
}

QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #0284c7;
    color: #ffffff;
}

QMessageBox {
    background-color: #161826;
    color: #f8fafc;
}

QMessageBox QLabel {
    color: #f8fafc;
}

/* Custom Object Named Frames Across Views & Dialogs */
QFrame#graphCard, QFrame#aiCard, QFrame#createDrawer, QFrame#telemetryBox,
QFrame#quickIntelDrawer, QFrame#priceSourcesHeaderFrame, QFrame#priceCalibFrame,
QFrame#multimodalSection, QFrame#countryHeaderFrame, QFrame#hopperTopBar,
QFrame#breadcrumbBar, QFrame#originCard, QFrame#returnCard, QFrame#timelineCtaCard,
QFrame#emptyBookCard, QFrame#bookSummaryCard, QFrame#bookReturnCard,
QFrame#alertsTopHalf, QFrame#alertsBottomHalf, QFrame#alertsCardsContainer {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #222638,
        stop:0.4 #1a1d2a,
        stop:1 #141520);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
}
"""

LIGHT_THEME = """
QMainWindow, QWidget#rootContainer, QDialog {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f8fafc,
        stop:0.45 #f1f5f9,
        stop:1 #e2e8f0);
    color: #0f172a;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', -apple-system, sans-serif;
    font-size: 13px;
}

/* Top Navigation Bar */
QFrame#topNavFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:1 #f8fafc);
    border-bottom: 1px solid #e2e8f0;
    border-radius: 0px;
}

QLabel#brandTitle {
    font-size: 14px;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: 0.8px;
}

QLabel#brandSubtitle {
    font-size: 11px;
    color: #64748b;
    font-weight: 500;
}

QFrame#navTabsFrame {
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 2px;
}

QPushButton#topNavBtn {
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11.5px;
    font-weight: 600;
    color: #64748b;
}

QPushButton#topNavBtn:hover {
    background-color: #e2e8f0;
    color: #0f172a;
}

QPushButton#topNavBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0078d4,
        stop:1 #005a9e);
    color: #ffffff;
    font-weight: 700;
}

/* Pill Combos & Buttons */
QComboBox#pillCombo, QPushButton#pillBtn, QPushButton#iconBtn {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 12px;
    color: #0f172a;
}

QComboBox#pillCombo:hover, QPushButton#pillBtn:hover, QPushButton#iconBtn:hover {
    background: #f8fafc;
    border-color: #0078d4;
}

QComboBox#pillCombo::drop-down {
    border: none;
    width: 16px;
}

QPushButton#rouletteBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f59e0b,
        stop:1 #d97706);
    color: #ffffff;
    font-size: 12px;
    font-weight: 700;
    border: 1px solid #d97706;
    border-radius: 6px;
    padding: 5px 12px;
}

QPushButton#rouletteBtn:hover {
    background: #d97706;
}

/* 1-Row Smart Pill Filter Bar */
QFrame#filterBarFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:1 #f8fafc);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

QLineEdit#searchBox {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 12px;
    color: #0f172a;
    font-size: 12px;
}

QLineEdit#searchBox:focus {
    border-color: #0078d4;
}

/* Modern Card Grid Tile (Light Mode) */
QScrollArea, QScrollArea#cardsScroll {
    background: transparent;
    border: none;
}

QScrollArea > QWidget, QScrollArea > QWidget > QWidget {
    background: transparent;
}

QFrame#fixtureCard, QFrame.modernTile {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.6 #fafafa,
        stop:1 #f4f6f9);
    border: 1px solid #e2e8f0;
    border-radius: 14px;
}

QFrame#fixtureCard:hover, QFrame.modernTile:hover {
    border-color: #0078d4;
    background: #ffffff;
}

QLabel#leagueTag {
    background-color: rgba(0, 103, 192, 0.12);
    border: 1px solid rgba(0, 103, 192, 0.25);
    color: #0067c0;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#dhBadge {
    background-color: rgba(239, 68, 68, 0.14);
    border: 1px solid rgba(239, 68, 68, 0.28);
    color: #dc2626;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 700;
}

QLabel#priceTag {
    color: #059669;
    font-size: 12px;
    font-weight: 800;
    background: rgba(5, 150, 105, 0.12);
    border: 1px solid rgba(5, 150, 105, 0.28);
    padding: 4px 10px;
    border-radius: 6px;
}

QLabel#priceTag:hover {
    background: rgba(5, 150, 105, 0.22);
    border: 1px solid rgba(5, 150, 105, 0.60);
}

QPushButton#starBtn {
    background-color: transparent;
    border: none;
    font-size: 16px;
    color: #f59e0b;
    padding: 0 4px;
}

QLabel#matchupTitle {
    font-size: 15px;
    font-weight: 800;
    color: #0f172a;
    margin-top: 3px;
    margin-bottom: 2px;
}

QLabel#arenaSubtitle {
    font-size: 12px;
    color: #64748b;
}

QLabel#routeSummary {
    font-size: 11px;
    color: #94a3b8;
    margin-top: 2px;
    margin-bottom: 4px;
}

QLabel#intelChip {
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    color: #334155;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#beerChip {
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.35);
    color: #b45309;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#atmosChip {
    background: rgba(244, 63, 94, 0.12);
    border: 1px solid rgba(244, 63, 94, 0.30);
    color: #e11d48;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipGreen {
    background-color: rgba(34, 197, 94, 0.15);
    border: 1px solid rgba(34, 197, 94, 0.30);
    color: #16a34a;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipBlue {
    background-color: rgba(59, 130, 246, 0.15);
    border: 1px solid rgba(59, 130, 246, 0.30);
    color: #2563eb;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#intelChipPurple {
    background-color: rgba(168, 85, 247, 0.15);
    border: 1px solid rgba(168, 85, 247, 0.30);
    color: #9333ea;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

/* Base PushButtons */
QPushButton {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11.5px;
    font-weight: 600;
    color: #1e293b;
}

QPushButton:hover {
    background-color: #e2e8f0;
    border-color: #0284c7;
    color: #0f172a;
}

QPushButton:pressed {
    background-color: #cbd5e1;
    color: #0f172a;
}

QPushButton:disabled {
    background-color: #f8fafc;
    border-color: #e2e8f0;
    color: #94a3b8;
}

/* Action Buttons */
QPushButton.primaryBtn, QPushButton[class="primaryBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0078d4,
        stop:1 #005a9e);
    color: #ffffff;
    border: 1px solid #005a9e;
    border-radius: 7px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
}

QPushButton.primaryBtn:hover, QPushButton[class="primaryBtn"]:hover {
    background-color: #1084d8;
}

QPushButton.secondaryBtn, QPushButton[class="secondaryBtn"] {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 600;
    color: #0f172a;
}

QPushButton.secondaryBtn:hover, QPushButton[class="secondaryBtn"]:hover {
    background-color: #e2e8f0;
    border-color: #94a3b8;
    color: #0f172a;
}

/* Hero Quick Stats Ribbon */
QFrame.heroRibbon, QFrame#heroRibbonFrame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:1 #f8fafc);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 4px 8px;
}

QFrame.heroTile {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 4px 8px;
}

QFrame.heroTile:hover {
    background: #f8fafc;
    border-color: #cbd5e1;
}

QFrame.heroTile[active="true"] {
    background: #f0f9ff;
    border: 1.5px solid #0284c7;
}

QLabel#heroTileTitle {
    font-size: 9px;
    font-weight: 700;
    color: #64748b;
    letter-spacing: 0.6px;
}

QLabel#heroTileValCyan {
    font-size: 13px;
    font-weight: 800;
    color: #0078d4;
}

QLabel#heroTileValGreen {
    font-size: 13px;
    font-weight: 800;
    color: #16a34a;
}

QLabel#heroTileValAmber {
    font-size: 13px;
    font-weight: 800;
    color: #d97706;
}

QLabel#heroTileValPurple {
    font-size: 13px;
    font-weight: 800;
    color: #7e22ce;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 8px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #cbd5e1;
    min-height: 25px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Sub-Tabs (Trip Guide) */
QPushButton.subTab {
    background-color: transparent;
    color: #64748b;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 600;
    font-size: 12px;
}

QPushButton.subTab:hover {
    background-color: #e2e8f0;
    color: #0f172a;
}

QPushButton.subTab:checked {
    background-color: #0078d4;
    color: #ffffff;
}

/* Groundhopper Dossier & Shared Cards */
QFrame.fluentCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.6 #fafafa,
        stop:1 #f4f6f9);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

QFrame.infoBarSuccess {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(16, 185, 129, 0.14),
        stop:1 rgba(5, 150, 105, 0.05));
    border: 1px solid rgba(16, 185, 129, 0.30);
    border-radius: 10px;
}

QFrame.infoBarBreak {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(245, 158, 11, 0.14),
        stop:1 rgba(217, 119, 6, 0.05));
    border: 1px solid rgba(245, 158, 11, 0.30);
    border-radius: 10px;
}

QPushButton.chipBtn {
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
    color: #0f172a;
}

QPushButton.chipBtn:hover {
    background: #e2e8f0;
    border-color: #0078d4;
}

/* Puck Drop Roulette Modal Styling */
QFrame.rouletteCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:1 #f8fafc);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

QFrame.jackpotFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(245, 158, 11, 0.15),
        stop:1 rgba(217, 119, 6, 0.06));
    border: 1px solid rgba(245, 158, 11, 0.38);
    border-radius: 12px;
}

QPushButton.spinBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f59e0b,
        stop:1 #d97706);
    color: #ffffff;
    font-size: 13px;
    font-weight: 800;
    border: 1px solid #d97706;
    border-radius: 8px;
    padding: 8px 18px;
}

QPushButton.spinBtn:hover {
    background: #d97706;
}

/* Dialog Labels & Tooltips */
QDialog QLabel {
    color: #0f172a;
}

QToolTip {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 11px;
}

/* General Dropdowns & Inputs */
QComboBox {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 12px;
    color: #0f172a;
}

QComboBox:hover {
    background: #f8fafc;
    border-color: #0078d4;
    color: #0f172a;
}

QComboBox::drop-down {
    border: none;
    width: 16px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #0f172a;
    selection-background-color: #0078d4;
    selection-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px;
}

QLineEdit, QSpinBox, QTextEdit {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 12px;
}

QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {
    border-color: #0078d4;
}

QDateEdit {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 0px 4px 0px 8px;
    color: #0f172a;
    font-size: 12px;
    font-weight: 600;
    min-height: 28px;
}

QDateEdit:hover {
    border-color: #0284c7;
}

QDateEdit:focus {
    border: 1.5px solid #0284c7;
    background: #f8fafc;
}

QDateEdit QLineEdit {
    color: #0f172a;
    background: transparent;
    border: none;
    padding: 0px;
    margin: 0px;
    font-size: 12px;
    font-weight: 600;
}

QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #cbd5e1;
    border-top-right-radius: 5px;
    border-bottom-right-radius: 5px;
    background: #f1f5f9;
}

QDateEdit::drop-down:hover {
    background: #e2e8f0;
}

QCalendarWidget QWidget#qt_datetimedit_calendar {
    background: #ffffff;
    border: 1px solid #0284c7;
    border-radius: 8px;
}

QCalendarWidget QToolButton {
    color: #0f172a;
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    margin: 2px;
    padding: 3px 6px;
    font-weight: bold;
    font-size: 11px;
}

QCalendarWidget QToolButton:hover {
    background-color: #0284c7;
    color: #ffffff;
}

QCalendarWidget QMenu {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
}

QCalendarWidget QSpinBox {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 2px;
}

QCalendarWidget QAbstractItemView:enabled {
    background-color: #ffffff;
    color: #1e293b;
    selection-background-color: #0284c7;
    selection-color: #ffffff;
    font-size: 11px;
}

QCalendarWidget QAbstractItemView:disabled {
    color: #94a3b8;
}

/* Modal Dialog Cards & Airport Matrix Tiles */
QFrame.cardBox, QFrame.filterSection, QFrame.airportCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.6 #fafafa,
        stop:1 #f4f6f9);
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}

QFrame.cardBox:hover, QFrame.airportCard:hover {
    border-color: #0078d4;
}

QFrame.activeAirportCard {
    background-color: #e0f2fe;
    border: 2px solid #0078d4;
    border-radius: 10px;
}

/* Action Button Aliases */
QPushButton.fluentPrimaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0078d4,
        stop:1 #005a9e);
    color: #ffffff;
    border: 1px solid #005a9e;
    border-radius: 7px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
}

QPushButton.fluentPrimaryBtn:hover {
    background-color: #1084d8;
}

QPushButton.fluentSecondaryBtn {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 600;
    color: #0f172a;
}

QPushButton.fluentSecondaryBtn:hover {
    background-color: #e2e8f0;
}

/* Horizontal Scrollbars */
QScrollBar:horizontal {
    border: none;
    background: transparent;
    height: 8px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background: #cbd5e1;
    min-width: 25px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Horizontal Sliders */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #e2e8f0;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #0078d4;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #0078d4;
    border: 1px solid #005a9e;
    width: 14px;
    margin-top: -4px;
    margin-bottom: -4px;
    border-radius: 7px;
}

QSlider::handle:horizontal:hover {
    background: #1084d8;
}

/* SpinBox Buttons & Arrows */
QSpinBox::up-button, QSpinBox::down-button {
    background: #f1f5f9;
    border: none;
    width: 16px;
    border-radius: 3px;
}

QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background: #0078d4;
}

QSpinBox::up-arrow, QSpinBox::down-arrow {
    width: 0px;
    height: 0px;
}

/* Splitters */
QSplitter::handle {
    background: #e2e8f0;
}

QSplitter::handle:hover {
    background: #0078d4;
}

/* Menus & Popups */
QMenu {
    background-color: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 4px;
}

QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #0078d4;
    color: #ffffff;
}

QMessageBox {
    background-color: #ffffff;
    color: #0f172a;
}

QMessageBox QLabel {
    color: #0f172a;
}

/* Custom Object Named Frames Across Views & Dialogs */
QFrame#graphCard, QFrame#aiCard, QFrame#createDrawer, QFrame#telemetryBox,
QFrame#quickIntelDrawer, QFrame#priceSourcesHeaderFrame, QFrame#priceCalibFrame,
QFrame#multimodalSection, QFrame#countryHeaderFrame, QFrame#hopperTopBar,
QFrame#breadcrumbBar, QFrame#originCard, QFrame#returnCard, QFrame#timelineCtaCard,
QFrame#emptyBookCard, QFrame#bookSummaryCard, QFrame#bookReturnCard,
QFrame#alertsTopHalf, QFrame#alertsBottomHalf, QFrame#alertsCardsContainer {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.6 #fafafa,
        stop:1 #f4f6f9);
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
"""

def get_theme_stylesheet(is_dark=True):
    return DARK_THEME if is_dark else LIGHT_THEME
