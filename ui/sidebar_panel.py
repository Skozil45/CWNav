from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QPushButton, QComboBox, QSpinBox, QToolButton,
    QSizePolicy, QFrame, QStackedWidget, QButtonGroup
)
from navigation import CATEGORIES
from ui.styles import (
    LOGO_ICON, SEARCH_ICON, NEAREST_ICON, NEARBY_ICON,
    apply_card_shadow
)


class SidebarPanel(QWidget):
    """Left navigation rail + clean mode-switched drawer + contextual route banner."""

    def __init__(self, window):
        super().__init__()
        self.window = window

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 4, 0)
        root.setSpacing(12)

        # ---------------------------------------------------------------------
        # 1. Left Cyan Navigation Rail
        # ---------------------------------------------------------------------
        rail = QFrame()
        rail.setObjectName('nav_rail')
        rail.setFixedWidth(72)
        apply_card_shadow(rail, blur=16, y_offset=4, alpha=24)

        rail_layout = QVBoxLayout(rail)
        rail_layout.setContentsMargins(8, 14, 8, 14)
        rail_layout.setSpacing(10)

        logo = QSvgWidget(LOGO_ICON)
        logo.setFixedSize(42, 42)
        logo.setToolTip('CWNav Indoor Navigation')
        logo.setStyleSheet('background: transparent;')
        rail_layout.addWidget(logo, 0, Qt.AlignmentFlag.AlignHCenter)
        rail_layout.addSpacing(8)

        self.rail_group = QButtonGroup(self)
        self.rail_group.setExclusive(True)

        self.btn_search = self._rail_button('Search', SEARCH_ICON, True)
        self.btn_nearest = self._rail_button('Nearest', NEAREST_ICON, False)
        self.btn_nearby = self._rail_button('Nearby', NEARBY_ICON, False)

        for index, btn in enumerate((self.btn_search, self.btn_nearest, self.btn_nearby)):
            self.rail_group.addButton(btn, index)
            rail_layout.addWidget(btn)

        rail_layout.addStretch()
        root.addWidget(rail)

        # ---------------------------------------------------------------------
        # 2. Right Drawer Column (Contextual Route Banner + Active Mode Card)
        # ---------------------------------------------------------------------
        drawer = QVBoxLayout()
        drawer.setContentsMargins(0, 0, 0, 0)
        drawer.setSpacing(12)

        # Contextual Route Card (hidden until a destination is chosen)
        self.route_card = QFrame()
        self.route_card.setObjectName('route_card')
        apply_card_shadow(self.route_card)
        route_layout = QVBoxLayout(self.route_card)
        route_layout.setContentsMargins(14, 12, 14, 12)
        route_layout.setSpacing(8)

        route_header = QHBoxLayout()
        route_header.setContentsMargins(0, 0, 0, 0)
        route_header.addWidget(self._heading('ACTIVE ROUTE'))
        route_header.addStretch()
        clear_btn = QPushButton('Clear')
        clear_btn.setObjectName('ghost_btn')
        clear_btn.clicked.connect(self.window.clear_destination)
        route_header.addWidget(clear_btn)
        route_layout.addLayout(route_header)

        self.route_label = self._label('')
        self.route_label.setObjectName('route_box')
        route_layout.addWidget(self.route_label)

        self.route_card.setVisible(False)
        drawer.addWidget(self.route_card)

        # Main Mode Card
        main_card = QFrame()
        main_card.setObjectName('card')
        apply_card_shadow(main_card)
        main_card_layout = QVBoxLayout(main_card)
        main_card_layout.setContentsMargins(14, 14, 14, 14)
        main_card_layout.setSpacing(10)

        self.pages = QStackedWidget()
        self.pages.setStyleSheet('background: transparent;')
        main_card_layout.addWidget(self.pages)
        drawer.addWidget(main_card, 1)

        # Page 0: Search Stores & Facilities
        search_page = QWidget()
        search_page.setStyleSheet('background: transparent;')
        sp_layout = QVBoxLayout(search_page)
        sp_layout.setContentsMargins(0, 0, 0, 0)
        sp_layout.setSpacing(10)
        sp_layout.addWidget(self._section_title('Find a store or facility'))

        self.search = QLineEdit()
        self.search.setPlaceholderText('Search name or unit, e.g. Fore or 53')
        self.search.setAccessibleName('Search stores by name or unit number')
        sp_layout.addWidget(self.search)

        self.stores = QListWidget()
        self.stores.setAccessibleName('Search results; Enter selects a destination')
        self.stores.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.stores.setWordWrap(True)
        sp_layout.addWidget(self.stores, 1)
        self.pages.addWidget(search_page)

        # Page 1: Nearest by Walking Route
        nearest_page = QWidget()
        nearest_page.setStyleSheet('background: transparent;')
        np_layout = QVBoxLayout(nearest_page)
        np_layout.setContentsMargins(0, 0, 0, 0)
        np_layout.setSpacing(12)
        np_layout.addWidget(self._section_title('Nearest by walking route'))

        self.route_category = QComboBox()
        self.route_category.addItems(CATEGORIES)
        self.route_category.setCurrentText('Dining')
        self.route_category.setAccessibleName('Category for shortest walking route')
        np_layout.addWidget(self.route_category)

        self.find_nearest = QPushButton('Find nearest')
        self.find_nearest.setObjectName('primary_btn')
        self.find_nearest.clicked.connect(self.window.find_nearest_place)
        np_layout.addWidget(self.find_nearest)

        self.nearest_status = self._label('')
        self.nearest_status.setObjectName('caption')
        self.nearest_status.setVisible(False)
        np_layout.addWidget(self.nearest_status)
        np_layout.addStretch()
        self.pages.addWidget(nearest_page)

        # Page 2: Nearby on Your Floor (Buffer Analysis)
        nearby_page = QWidget()
        nearby_page.setStyleSheet('background: transparent;')
        nb_layout = QVBoxLayout(nearby_page)
        nb_layout.setContentsMargins(0, 0, 0, 0)
        nb_layout.setSpacing(10)
        nb_layout.addWidget(self._section_title('Nearby on your floor'))

        self.category = QComboBox()
        self.category.addItems(CATEGORIES)
        self.category.setAccessibleName('Facility category')
        self.category.setCurrentText('Dining')
        nb_layout.addWidget(self.category)

        radius_row = QHBoxLayout()
        radius_label = QLabel('Radius')
        self.radius = QSpinBox()
        self.radius.setRange(5, 60)
        self.radius.setValue(20)
        self.radius.setSuffix(' m')
        self.radius.setAccessibleName('Search radius in meters')
        radius_label.setBuddy(self.radius)
        radius_row.addWidget(radius_label)
        radius_row.addWidget(self.radius)
        nb_layout.addLayout(radius_row)

        nearby_box = QVBoxLayout()
        nearby_box.setSpacing(0)

        self.near_status = QLabel('')
        self.near_status.setObjectName('near_header')
        self.near_status.setTextFormat(Qt.TextFormat.PlainText)
        nearby_box.addWidget(self.near_status)

        self.nearby_list = QListWidget()
        self.nearby_list.setObjectName('nearby_list')
        self.nearby_list.setAccessibleName('Nearby facilities; Enter selects a destination')
        self.nearby_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nearby_list.setWordWrap(True)
        nearby_box.addWidget(self.nearby_list, 1)

        nb_layout.addLayout(nearby_box, 1)
        self.pages.addWidget(nearby_page)

        root.addLayout(drawer, 1)
        self._wire_signals()

    def _wire_signals(self) -> None:
        self.rail_group.idClicked.connect(self.pages.setCurrentIndex)
        self.search.textChanged.connect(self.window.filter_stores)
        self.stores.itemClicked.connect(self.window.select_item)
        self.stores.itemActivated.connect(self.window.select_item)
        self.nearby_list.itemClicked.connect(self.window.select_item)
        self.nearby_list.itemActivated.connect(self.window.select_item)
        self.category.currentTextChanged.connect(self.window.refresh)
        self.radius.valueChanged.connect(self.window.refresh)

    def set_route_visible(self, visible: bool) -> None:
        self.route_card.setVisible(visible)

    def _rail_button(self, text: str, icon_path: str, checked: bool) -> QToolButton:
        btn = QToolButton()
        btn.setObjectName('rail_btn')
        btn.setText(text)
        btn.setIcon(QIcon(icon_path))
        btn.setIconSize(QSize(20, 20))
        btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn.setCheckable(True)
        btn.setChecked(checked)
        btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        btn.setAccessibleName(text)
        return btn

    def _section_title(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.TextFormat.PlainText)
        lbl.setObjectName('section_title')
        return lbl

    def _heading(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.TextFormat.PlainText)
        lbl.setObjectName('heading')
        return lbl

    def _label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.TextFormat.PlainText)
        lbl.setWordWrap(True)
        return lbl
