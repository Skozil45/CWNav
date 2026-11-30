from pathlib import Path
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget

ASSETS_DIR = Path(__file__).resolve().parent / 'assets'
CHECK_ICON = (ASSETS_DIR / 'check.svg').as_posix()
ARROW_DOWN_ICON = (ASSETS_DIR / 'arrow_down.svg').as_posix()
ARROW_UP_ICON = (ASSETS_DIR / 'arrow_up.svg').as_posix()

# Soft-UI / Neumorphic Palette Tokens
ACCENT = '#0097A7'
ACCENT_HOVER = '#00ACC1'
ACCENT_DEEP = '#00838F'
ACCENT_TINT = '#E0F4F7'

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
    blur: int = 14,
    y_offset: int = 3,
    alpha: int = 18
) -> None:
    """Attach a subtle drop shadow to give a raised soft-UI card effect."""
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

/* Raised card containers */
QFrame#card {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 14px;
}}
QFrame#card QWidget {{
    background: transparent;
}}
QFrame#toolbar_card {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 12px;
}}
QFrame#toolbar_card QWidget {{
    background: transparent;
}}

/* Typography */
QLabel#title {{
    font-size: 26px;
    font-weight: 700;
    color: {ACCENT};
    background: transparent;
}}
QLabel#subtitle {{
    font-size: 13px;
    font-weight: 500;
    color: {TEXT_SECONDARY};
    background: transparent;
}}
QLabel#heading {{
    font-size: 12px;
    font-weight: 700;
    color: {TEXT_SECONDARY};
    letter-spacing: 0.4px;
    background: transparent;
}}
QLabel#caption {{
    font-size: 12px;
    color: {TEXT_SECONDARY};
    background: transparent;
}}
QLabel#route_box {{
    background: {SURFACE_ALT};
    border: 1px solid {CARD_BORDER};
    border-radius: 10px;
    padding: 10px 12px;
    color: {TEXT_PRIMARY};
}}

/* Accordion headers */
QToolButton#accordion {{
    background: {SURFACE_ALT};
    border: 1px solid {CARD_BORDER};
    border-radius: 10px;
    padding: 8px 12px;
    font-weight: 600;
    color: {TEXT_PRIMARY};
    text-align: left;
}}
QToolButton#accordion:hover {{
    background: {ACCENT_TINT};
    border-color: {ACCENT};
}}
QToolButton#accordion:focus {{
    border: 1.5px solid {ACCENT};
}}

/* Buttons */
QPushButton {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 7px 14px;
    min-height: 18px;
    font-weight: 500;
    color: {TEXT_PRIMARY};
}}
QPushButton:hover {{
    background: {ACCENT_TINT};
    border-color: {ACCENT};
    color: {ACCENT_DEEP};
}}
QPushButton:pressed {{
    background: #CCEBF0;
}}
QPushButton:disabled {{
    color: {TEXT_MUTED};
    background: #F1F4F6;
    border-color: {CARD_BORDER};
}}

QPushButton#primary_btn {{
    background: {ACCENT};
    color: {SURFACE};
    border: 1px solid {ACCENT};
    border-radius: 10px;
    padding: 8px 16px;
    font-weight: 600;
}}
QPushButton#primary_btn:hover {{
    background: {ACCENT_HOVER};
    border-color: {ACCENT_HOVER};
    color: {SURFACE};
}}
QPushButton#primary_btn:pressed {{
    background: {ACCENT_DEEP};
    border-color: {ACCENT_DEEP};
}}
QPushButton#primary_btn:disabled {{
    background: #CFD8DC;
    border-color: #CFD8DC;
    color: #FFFFFF;
}}

QPushButton#ghost_btn {{
    background: {SURFACE_ALT};
    color: {TEXT_SECONDARY};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 500;
}}
QPushButton#ghost_btn:hover {{
    background: #FFEBE8;
    border-color: #EF9A9A;
    color: #C62828;
}}

/* Inputs */
QLineEdit {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 7px 12px;
    min-height: 18px;
    color: {TEXT_PRIMARY};
}}
QLineEdit:focus {{
    background: {SURFACE};
    border: 1.5px solid {ACCENT};
}}

QPushButton:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QListWidget:focus {{
    border: 1.5px solid {ACCENT};
}}

/* ComboBox */
QComboBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding: 5px 28px 5px 10px;
    min-height: 20px;
    color: {TEXT_PRIMARY};
}}
QComboBox:hover {{
    border-color: {ACCENT};
    background: {SURFACE};
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid {CARD_BORDER};
    background: transparent;
}}
QComboBox::down-arrow {{
    image: url({ARROW_DOWN_ICON});
    width: 12px;
    height: 12px;
}}
QComboBox QAbstractItemView {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 8px;
    selection-background-color: {ACCENT_TINT};
    selection-color: {ACCENT_DEEP};
    outline: none;
}}

/* SpinBox & DoubleSpinBox */
QSpinBox, QDoubleSpinBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding-right: 22px;
    padding-left: 10px;
    padding-top: 4px;
    padding-bottom: 4px;
    min-height: 20px;
    color: {TEXT_PRIMARY};
}}
QSpinBox:hover, QDoubleSpinBox:hover {{
    border-color: {ACCENT};
    background: {SURFACE};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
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
    width: 20px;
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
    padding: 3px;
    outline: none;
}}
QListWidget::item {{
    padding: 7px 9px;
    border-bottom: 1px solid #EAEFF2;
    border-radius: 6px;
}}
QListWidget::item:hover {{
    background: #EDF5F7;
}}
QListWidget::item:selected {{
    background: {ACCENT_TINT};
    color: {ACCENT_DEEP};
}}

/* Nearby results unified card header & list */
QLabel#near_header {{
    background: #EAF2F5;
    color: {TEXT_PRIMARY};
    font-weight: 600;
    font-size: 12px;
    padding: 7px 10px;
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
    border: 1px solid {CARD_BORDER};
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
    spacing: 8px;
    background: transparent;
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 6px;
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
