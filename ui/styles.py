from pathlib import Path
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QStyle, QStyledItemDelegate, QWidget

ASSETS_DIR = Path(__file__).resolve().parent / 'assets'
LOGO_ICON = (ASSETS_DIR / 'cwnav_logo.svg').as_posix()
RAIL_LOGO_ICON = (ASSETS_DIR / 'cwnav_rail_logo.svg').as_posix()
CHECK_ICON = (ASSETS_DIR / 'check.svg').as_posix()
ARROW_DOWN_ICON = (ASSETS_DIR / 'arrow_down.svg').as_posix()
ARROW_UP_ICON = (ASSETS_DIR / 'arrow_up.svg').as_posix()
SEARCH_ICON = (ASSETS_DIR / 'icon_search.svg').as_posix()
NEAREST_ICON = (ASSETS_DIR / 'icon_nearest.svg').as_posix()
NEARBY_ICON = (ASSETS_DIR / 'icon_nearby.svg').as_posix()
ZOOM_IN_ICON = (ASSETS_DIR / 'icon_zoom_in.svg').as_posix()
ZOOM_OUT_ICON = (ASSETS_DIR / 'icon_zoom_out.svg').as_posix()
RESET_ICON = (ASSETS_DIR / 'icon_reset.svg').as_posix()
CLOSE_ICON = (ASSETS_DIR / 'icon_close.svg').as_posix()

# Unified Ocean-Teal & Soft-UI Palette
ACCENT = '#1E6B7B'
ACCENT_HOVER = '#257B8C'
ACCENT_DEEP = '#155260'
ACCENT_TEXT = '#1E6B7B'
ACCENT_TINT = '#E4F1F4'
ACCENT_SOFT = '#DCEEF2'

BG = '#ECEFF1'
SURFACE = '#FFFFFF'
SURFACE_ALT = '#F5F8FA'
BORDER = '#D5DDE0'
CARD_BORDER = '#E1E7EA'

TEXT_PRIMARY = '#263238'
TEXT_SECONDARY = '#546E7A'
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


class UnderlineItemDelegate(QStyledItemDelegate):
    """Draw QComboBox popup items with a clean bottom underline on hover/selection instead of a box."""

    def sizeHint(self, option, index) -> QSize:
        size = super().sizeHint(option, index)
        return QSize(size.width() + 16, max(size.height() + 6, 28))

    def paint(self, painter, option, index) -> None:
        painter.save()
        hovered = bool(option.state & (QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_Selected))
        painter.setPen(QColor(ACCENT if hovered else TEXT_PRIMARY))
        text_rect = option.rect.adjusted(8, 0, -8, -2)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, str(index.data()))
        if hovered:
            painter.setPen(QPen(QColor(ACCENT), 2))
            y = option.rect.bottom() - 2
            painter.drawLine(option.rect.left() + 8, y, option.rect.right() - 8, y)
        painter.restore()


def style_combo(combo) -> None:
    """Apply underline delegate and translucent rounded popup frame to any QComboBox."""
    combo.setItemDelegate(UnderlineItemDelegate(combo))
    combo.view().setFocusPolicy(Qt.FocusPolicy.NoFocus)
    popup = combo.view().window()
    popup.setWindowFlags(
        popup.windowFlags()
        | Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.NoDropShadowWindowHint
    )
    popup.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
    popup.setStyleSheet('background: transparent; border: none;')
    combo.view().setSpacing(0)
    combo.view().setStyleSheet(
        f'background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; padding: 6px 6px 2px 6px;'
    )


STYLE = f'''
QWidget {{
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 400;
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
    background: {ACCENT};
    border-radius: 15px;
}}
QFrame#nav_rail[open="true"] {{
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
    font-weight: 400;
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
    background: #EDF6FC;
    border: 1.5px solid #90CAF9;
    border-radius: 12px;
}}
QFrame#route_card QLabel#heading {{
    color: #1565C0;
}}
QFrame#route_card QPushButton#link_btn {{
    color: #1565C0;
}}
QFrame#route_card QPushButton#link_btn:hover {{
    color: #0D47A1;
}}
QFrame#splash_card {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 16px;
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

/* Typography: uniform weight (400), hierarchy via size & subtle tone */
QLabel {{
    background: transparent;
    font-weight: 400;
}}
QLabel#mall_title {{
    font-size: 18px;
    color: {TEXT_PRIMARY};
}}
QLabel#section_title {{
    font-size: 15px;
    color: {TEXT_PRIMARY};
}}
QLabel#heading {{
    font-size: 14px;
    color: {TEXT_PRIMARY};
}}
QLabel#caption {{
    font-size: 12px;
    color: {TEXT_SECONDARY};
}}
QLabel#route_box {{
    background: {SURFACE};
    border: 1px solid {CARD_BORDER};
    border-radius: 9px;
    padding: 9px 12px;
    color: {TEXT_PRIMARY};
}}

/* Buttons: consistent 34px height across toolbar & panels */
QPushButton {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 6px 14px;
    min-height: 20px;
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
    border-radius: 10px;
    padding: 0px;
    min-height: 0px;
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
    padding: 0px;
    min-height: 0px;
}}
QPushButton#close_btn:hover {{
    background: #ECEFF1;
}}

/* Primary action button */
QPushButton#primary_btn {{
    background: {ACCENT_SOFT};
    color: {ACCENT_TEXT};
    border: 1.5px solid {ACCENT};
    border-radius: 10px;
    padding: 6px 16px;
    min-height: 20px;
}}
QPushButton#primary_btn:hover {{
    background: #C9E5EC;
    border-color: {ACCENT_DEEP};
    color: {ACCENT_DEEP};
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
    padding: 6px 10px;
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

/* Unified ComboBox with underline hover across ALL dropdowns */
QComboBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 6px 30px 6px 12px;
    min-height: 20px;
    color: {TEXT_PRIMARY};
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
    padding: 4px 8px;
    outline: none;
}}
QComboBox QAbstractItemView::item {{
    background-color: {SURFACE};
    color: {TEXT_PRIMARY};
    padding: 6px 6px;
    border-bottom: 2px solid transparent;
    border-radius: 0px;
}}
QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected {{
    background-color: transparent;
    color: {ACCENT_TEXT};
    border-bottom: 2px solid {ACCENT};
}}

/* SpinBox & DoubleSpinBox */
QSpinBox, QDoubleSpinBox {{
    background: {SURFACE_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 5px 24px 5px 6px;
    min-height: 22px;
    color: {TEXT_PRIMARY};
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
'''
