from pathlib import Path
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget

ASSETS_DIR = Path(__file__).resolve().parent / 'assets'
LOGO_ICON = (ASSETS_DIR / 'cwnav_logo.svg').as_posix()
CHECK_ICON = (ASSETS_DIR / 'check.svg').as_posix()
ARROW_DOWN_ICON = (ASSETS_DIR / 'arrow_down.svg').as_posix()
ARROW_UP_ICON = (ASSETS_DIR / 'arrow_up.svg').as_posix()
SEARCH_ICON = (ASSETS_DIR / 'icon_search.svg').as_posix()
NEAREST_ICON = (ASSETS_DIR / 'icon_nearest.svg').as_posix()
NEARBY_ICON = (ASSETS_DIR / 'icon_nearby.svg').as_posix()
ZOOM_IN_ICON = (ASSETS_DIR / 'icon_zoom_in.svg').as_posix()
ZOOM_OUT_ICON = (ASSETS_DIR / 'icon_zoom_out.svg').as_posix()
RESET_ICON = (ASSETS_DIR / 'icon_reset.svg').as_posix()

# Soft-UI / Neumorphic Palette Tokens (calmer ocean-teal)
ACCENT = '#1E6B7B'
ACCENT_HOVER = '#257B8C'
ACCENT_DEEP = '#155260'
ACCENT_TEXT = '#154E5A'
ACCENT_TINT = '#E4F1F4'
ACCENT_SOFT = '#DCEEF2'

BG = '#ECEFF1'
SURFACE = '#FFFFFF'
SURFACE_ALT = '#F5F8FA'
BORDER = '#D5DDE0'
CARD_BORDER = '#E1E7EA'

TEXT_PRIMARY = '#263238'
TEXT_SECONDARY = '#607D8B'
TEXT_MUTED = '#90A4AE'

PLAYER_COLOR = '#E53935'
DEST_COLOR = '#E65100'
CONNECTOR_COLOR = '#7E57C2'
EXIT_COLOR = '#2E7D32'
GRAPH_COLOR = '#78909C'


def apply_card_shadow(
    widget: QWidget,
    blur: int = 12,
    y_offset: int = 2,
    alpha: int = 16
) -> None:
    """Attach a subtle drop shadow to static card containers (never on QGraphicsView)."""
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, y_offset)
    shadow.setColor(QColor(38, 50, 56, alpha))
    widget.setGraphicsEffect(shadow)


STYLE = f'''
QWidget {{
    font-family: "Segoe UI";
    font-size: 13px;
    color: {TEXT_PRIMARY};
    background: {BG};
}}
QMainWindow {{
    background: {BG};
}}

/* Unified Sidebar Shell (rail + drawer attached seamlessly) */
QFrame#sidebar_shell {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 16px;
}}
QFrame#nav_rail {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #257B8C, stop:1 #1A5C6B);
    border-top-left-radius: 15px;
    border-bottom-left-radius: 15px;
    border-top-right-radius: 0px;
    border-bottom-right-radius: 0px;
}}
QToolButton#rail_btn {{
    background: transparent;
    border: none;
    border-radius: 10px;
    padding: 9px 4px;
    color: #DCEEF2;
    font-size: 11px;
    font-weight: 500;
}}
QToolButton#rail_btn:hover {{
    background: rgba(255, 255, 255, 0.14);
    color: #FFFFFF;
}}
QToolButton#rail_btn:checked {{
    background: rgba(255, 255, 255, 0.24);
    color: #FFFFFF;
}}

/* Card containers */
QFrame#route_card {{
    background: {SURFACE_ALT};
    border: 1px solid {CARD_BORDER};
    border-radius: 12px;
}}
QFrame#toolbar_card {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 12px;
}}
QFrame#legend_card, QFrame#coord_pill, QFrame#notif_banner {{
    background: rgba(255, 255, 255, 244);
    border: 1px solid {BORDER};
    border-radius: 10px;
}}

/* Typography: strictly 2 weights (400 normal, 500 medium) */
QLabel {{
    background: transparent;
    font-weight: 400;
}}
QLabel#mall_title {{
    font-size: 18px;
    font-weight: 400;
    color: {TEXT_PRIMARY};
}}
QLabel#section_title {{
    font-size: 14px;
    font-weight: 500;
    color: {TEXT_PRIMARY};
}}
QLabel#heading {{
    font-size: 13px;
    font-weight: 500;
    color: {ACCENT_TEXT};
}}
QLabel#caption {{
    font-size: 12px;
    font-weight: 400;
    color: {TEXT_SECONDARY};
}}
QLabel#route_box {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 9px;
    padding: 9px 12px;
    color: {TEXT_PRIMARY};
    font-weight: 400;
}}

/* Buttons */
QPushButton {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 6px 14px;
    min-height: 20px;
    font-weight: 500;
    color: {TEXT_PRIMARY};
}}
QPushButton:hover {{
    background: {ACCENT_TINT};
    border-color: {ACCENT};
    color: {ACCENT_TEXT};
}}
QPushButton:pressed {{
    background: #CFE4E9;
}}
QPushButton:disabled {{
    color: {TEXT_MUTED};
    background: #F1F4F6;
    border-color: {CARD_BORDER};
}}

QPushButton#icon_btn {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding: 5px;
    min-width: 32px;
    min-height: 32px;
}}
QPushButton#icon_btn:hover {{
    background: {ACCENT_TINT};
    border-color: {ACCENT};
}}

QPushButton#link_btn {{
    background: transparent;
    border: none;
    padding: 2px 4px;
    min-height: 16px;
    color: {ACCENT_TEXT};
    font-size: 12px;
    font-weight: 500;
    text-align: left;
}}
QPushButton#link_btn:hover {{
    color: {ACCENT_DEEP};
    text-decoration: underline;
}}

QPushButton#close_btn {{
    background: transparent;
    border: none;
    border-radius: 6px;
    padding: 2px 6px;
    min-height: 16px;
    color: {TEXT_SECONDARY};
    font-weight: 500;
}}
QPushButton#close_btn:hover {{
    background: #ECEFF1;
    color: {TEXT_PRIMARY};
}}

/* Primary action button */
QPushButton#primary_btn {{
    background: {ACCENT_SOFT};
    color: {ACCENT_TEXT};
    border: 1.5px solid {ACCENT};
    border-radius: 10px;
    padding: 7px 16px;
    font-weight: 500;
}}
QPushButton#primary_btn:hover {{
    background: #C9E5EC;
    border-color: {ACCENT_DEEP};
    color: #0F3E47;
}}
QPushButton#primary_btn:pressed {{
    background: #B6DBE4;
}}
QPushButton#primary_btn:disabled {{
    background: #EDF1F3;
    border-color: {CARD_BORDER};
    color: {TEXT_MUTED};
}}

QPushButton#ghost_btn {{
    background: {SURFACE};
    color: {TEXT_SECONDARY};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 4px 10px;
    min-height: 16px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#ghost_btn:hover {{
    background: #FFEBE8;
    border-color: #EF9A9A;
    color: #C62828;
}}

/* Inputs with comfortable left padding */
QLineEdit {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 7px 14px;
    min-height: 20px;
    color: {TEXT_PRIMARY};
}}
QLineEdit:focus {{
    background: {SURFACE};
    border: 1.5px solid {ACCENT};
}}

QPushButton:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QListWidget:focus {{
    border: 1.5px solid {ACCENT};
}}

/* Unified ComboBox with explicit light popup */
QComboBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 5px 30px 5px 14px;
    min-height: 22px;
    color: {TEXT_PRIMARY};
    font-weight: 500;
}}
QComboBox:hover {{
    border-color: {ACCENT};
    background: {SURFACE};
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 26px;
    border: none;
    background: transparent;
}}
QComboBox::down-arrow {{
    image: url({ARROW_DOWN_ICON});
    width: 12px;
    height: 12px;
}}
QComboBox QAbstractItemView {{
    background-color: {SURFACE};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 4px;
    selection-background-color: {ACCENT_TINT};
    selection-color: {ACCENT_TEXT};
    outline: none;
}}
QComboBox QAbstractItemView::item {{
    background-color: {SURFACE};
    color: {TEXT_PRIMARY};
    padding: 6px 10px;
    border-radius: 6px;
}}
QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected {{
    background-color: {ACCENT_TINT};
    color: {ACCENT_TEXT};
}}

/* SpinBox & DoubleSpinBox with generous left padding */
QSpinBox, QDoubleSpinBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 5px 24px 5px 14px;
    min-height: 22px;
    color: {TEXT_PRIMARY};
    font-weight: 500;
}}
QSpinBox:hover, QDoubleSpinBox:hover {{
    border-color: {ACCENT};
    background: {SURFACE};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid {CARD_BORDER};
    border-bottom: 1px solid {CARD_BORDER};
    background: transparent;
}}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover {{
    background: {ACCENT_TINT};
}}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
    image: url({ARROW_UP_ICON});
    width: 10px;
    height: 10px;
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: padding;
    subcontrol-position: bottom right;
    width: 22px;
    border-left: 1px solid {CARD_BORDER};
    background: transparent;
}}
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {ACCENT_TINT};
}}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    image: url({ARROW_DOWN_ICON});
    width: 10px;
    height: 10px;
}}

/* ListWidget */
QListWidget {{
    background: {SURFACE_ALT};
    border: 1px solid {CARD_BORDER};
    border-radius: 10px;
    padding: 4px;
    outline: none;
}}
QListWidget::item {{
    padding: 8px 10px;
    border-bottom: 1px solid #EAEFF2;
    border-radius: 6px;
}}
QListWidget::item:hover {{
    background: #EDF5F7;
}}
QListWidget::item:selected {{
    background: {ACCENT_TINT};
    color: {ACCENT_TEXT};
}}

/* Nearby results unified card header & list */
QLabel#near_header {{
    background: #EAF2F5;
    color: {TEXT_PRIMARY};
    font-weight: 400;
    font-size: 12px;
    padding: 7px 12px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    border: 1px solid {CARD_BORDER};
    border-bottom: 1px solid {BORDER};
}}
QListWidget#nearby_list {{
    border-top: none;
    border-top-left-radius: 0;
    border-top-right-radius: 0;
}}

/* Map graphics view & scroll */
QGraphicsView {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 14px;
}}
QScrollArea {{
    border: none;
    background: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 4px 2px 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: #CFD8DC;
    border-radius: 4px;
    min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{
    background: #B0BEC5;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
    height: 0px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
    margin: 2px 4px 2px 4px;
}}
QScrollBar::handle:horizontal {{
    background: #CFD8DC;
    border-radius: 4px;
    min-width: 28px;
}}
QScrollBar::handle:horizontal:hover {{
    background: #B0BEC5;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: none;
    width: 0px;
}}

QToolTip {{
    background: {SURFACE};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 4px 8px;
}}

/* Rounded Checkbox with checkmark inside */
QCheckBox {{
    spacing: 7px;
    background: transparent;
}}
QCheckBox::indicator {{
    width: 17px;
    height: 17px;
    border-radius: 5px;
}}
QCheckBox::indicator:unchecked {{
    background: {SURFACE};
    border: 1.5px solid {TEXT_MUTED};
}}
QCheckBox::indicator:unchecked:hover {{
    border-color: {ACCENT};
    background: {ACCENT_TINT};
}}
QCheckBox::indicator:checked {{
    background: {ACCENT};
    border: 1.5px solid {ACCENT};
    image: url({CHECK_ICON});
}}
QCheckBox::indicator:checked:hover {{
    background: {ACCENT_HOVER};
    border-color: {ACCENT_HOVER};
}}

/* Splitter handle */
QSplitter::handle {{
    background: transparent;
    width: 6px;
}}
'''
