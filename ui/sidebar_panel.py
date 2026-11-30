from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QPushButton, QComboBox, QSpinBox, QToolButton,
    QSizePolicy, QFrame, QStackedWidget
)
from navigation import CATEGORIES
from ui.styles import (
    RAIL_LOGO_ICON, SEARCH_ICON, NEAREST_ICON, NEARBY_ICON,
    style_combo, apply_card_shadow
)


class SidebarPanel(QWidget):
    """Unified attached rail + toggleable drawer (closed by default)."""

    RAIL_WIDTH = 62
    OPEN_WIDTH = 344

    def __init__(self, window):
        super().__init__()
        self.window = window
        self.active_tab: int | None = None

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Unified shell so the teal rail and white drawer stick together seamlessly
        self.shell = QFrame()
        self.shell.setObjectName('sidebar_shell')
        shell_layout = QHBoxLayout(self.shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)

        # ---------------------------------------------------------------------
        # 1. Left Ocean-Teal Navigation Rail
        # ---------------------------------------------------------------------
        self.rail = QFrame()
        self.rail.setObjectName('nav_rail')
        self.rail.setProperty('open', 'false')
        self.rail.setFixedWidth(self.RAIL_WIDTH)

        rail_layout = QVBoxLayout(self.rail)
        rail_layout.setContentsMargins(6, 12, 6, 12)
        rail_layout.setSpacing(8)

        logo = QSvgWidget(RAIL_LOGO_ICON)
        logo.setFixedSize(38, 38)
        logo.setToolTip('CWNav Indoor Navigation')
        logo.setStyleSheet('background: transparent;')
        rail_layout.addWidget(logo, 0, Qt.AlignmentFlag.AlignHCenter)
        rail_layout.addSpacing(6)

        self.btn_search = self._rail_button('Search', SEARCH_ICON)
        self.btn_nearest = self._rail_button('Nearest', NEAREST_ICON)
        self.btn_nearby = self._rail_button('Nearby', NEARBY_ICON)
        self.rail_buttons = [self.btn_search, self.btn_nearest, self.btn_nearby]

        for index, btn in enumerate(self.rail_buttons):
            btn.clicked.connect(lambda _checked=False, idx=index: self.toggle_tab(idx))
            rail_layout.addWidget(btn)

        rail_layout.addStretch()
        shell_layout.addWidget(self.rail)

        # ---------------------------------------------------------------------
        # 2. Attached Drawer Panel (collapsed by default)
        # ---------------------------------------------------------------------
        self.drawer_widget = QWidget()
        self.drawer_widget.setStyleSheet('background: transparent;')
        drawer = QVBoxLayout(self.drawer_widget)
        drawer.setContentsMargins(12, 12, 12, 12)
        drawer.setSpacing(10)

        # Contextual Route Card (hidden until a destination is chosen)
        self.route_card = QFrame()
        self.route_card.setObjectName('route_card')
        route_layout = QVBoxLayout(self.route_card)
        route_layout.setContentsMargins(12, 10, 12, 10)
        route_layout.setSpacing(6)

        route_header = QHBoxLayout()
        route_header.setContentsMargins(0, 0, 0, 0)
        route_header.addWidget(self._heading('Active route'))
        route_header.addStretch()
        clear_btn = QPushButton('Clear')
        clear_btn.setObjectName('ghost_btn')
        clear_btn.clicked.connect(self.window.clear_destination)
        route_header.addWidget(clear_btn)
        route_layout.addLayout(route_header)

        self.route_label = self._label('')
        self.route_label.setObjectName('route_box')
        route_layout.addWidget(self.route_label)

        self.more_info_btn = QPushButton('More info')
        self.more_info_btn.setObjectName('link_btn')
        self.more_info_btn.setCheckable(True)
        self.more_info_btn.setChecked(False)
        route_layout.addWidget(self.more_info_btn)

        self.route_details = self._label('')
        self.route_details.setObjectName('caption')
        self.route_details.setVisible(False)
        route_layout.addWidget(self.route_details)
        self.more_info_btn.toggled.connect(self._toggle_route_details)

        self.route_card.setVisible(False)
        drawer.addWidget(self.route_card)

        self.pages = QStackedWidget()
        self.pages.setStyleSheet('background: transparent;')
        drawer.addWidget(self.pages, 1)

        # Page 0: Search Stores & Facilities
        search_page = QWidget()
        search_page.setStyleSheet('background: transparent;')
        sp_layout = QVBoxLayout(search_page)
        sp_layout.setContentsMargins(0, 0, 0, 0)
        sp_layout.setSpacing(10)
        sp_layout.addWidget(self._section_title('Find a store or facility'))

        self.search = QLineEdit()
        self.search.setTextMargins(8, 0, 6, 0)
        self.search.setPlaceholderText('Search name or unit, e.g. Fore or 53')
        self.search.setAccessibleName('Search stores by name or unit number')
        sp_layout.addWidget(self.search)

        self.stores = QListWidget()
        self.stores.setAccessibleName('Search results; Enter selects a destination')
        self.stores.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.stores.setWordWrap(True)
        sp_layout.addWidget(self.stores, 1)
        self.pages.addWidget(search_page)

        # Page 1: Nearest by Walking Route (sorted nearest -> farthest list)
        nearest_page = QWidget()
        nearest_page.setStyleSheet('background: transparent;')
        np_layout = QVBoxLayout(nearest_page)
        np_layout.setContentsMargins(0, 0, 0, 0)
        np_layout.setSpacing(10)
        np_layout.addWidget(self._section_title('Nearest by walking route'))

        self.route_category = QComboBox()
        self.route_category.addItems(CATEGORIES)
        self.route_category.setCurrentText('Dining')
        self.route_category.setAccessibleName('Category for shortest walking route')
        style_combo(self.route_category)
        np_layout.addWidget(self.route_category)

        self.find_nearest = QPushButton('Select nearest')
        self.find_nearest.setObjectName('primary_btn')
        self.find_nearest.clicked.connect(self.window.find_nearest_place)
        np_layout.addWidget(self.find_nearest)

        self.nearest_list = QListWidget()
        self.nearest_list.setAccessibleName('Destinations sorted from nearest to farthest')
        self.nearest_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nearest_list.setWordWrap(True)
        np_layout.addWidget(self.nearest_list, 1)
        self.pages.addWidget(nearest_page)

        # Page 2: Nearby on Your Floor (Buffer Analysis, clean list without header)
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
        style_combo(self.category)
        nb_layout.addWidget(self.category)

        radius_row = QHBoxLayout()
        radius_label = QLabel('Radius')
        self.radius = QSpinBox()
        self.radius.lineEdit().setTextMargins(8, 0, 0, 0)
        self.radius.setRange(5, 60)
        self.radius.setValue(20)
        self.radius.setSuffix(' m')
        self.radius.setAccessibleName('Search radius in meters')
        radius_label.setBuddy(self.radius)
        radius_row.addWidget(radius_label)
        radius_row.addWidget(self.radius)
        nb_layout.addLayout(radius_row)

        self.nearby_list = QListWidget()
        self.nearby_list.setAccessibleName('Nearby facilities; Enter selects a destination')
        self.nearby_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nearby_list.setWordWrap(True)
        nb_layout.addWidget(self.nearby_list, 1)
        self.pages.addWidget(nearby_page)

        shell_layout.addWidget(self.drawer_widget, 1)
        outer.addWidget(self.shell)

        # Start collapsed
        self.drawer_widget.setVisible(False)
        self.setFixedWidth(self.RAIL_WIDTH + 2)
        self._wire_signals()

    def _wire_signals(self) -> None:
        self.search.textChanged.connect(self.window.filter_stores)
        self.stores.itemClicked.connect(self.window.select_item)
        self.stores.itemActivated.connect(self.window.select_item)
        self.nearest_list.itemClicked.connect(self.window.select_item)
        self.nearest_list.itemActivated.connect(self.window.select_item)
        self.route_category.currentTextChanged.connect(self.window.refresh_nearest_list)
        self.nearby_list.itemClicked.connect(self.window.select_item)
        self.nearby_list.itemActivated.connect(self.window.select_item)
        self.category.currentTextChanged.connect(self.window.refresh)
        self.radius.valueChanged.connect(self.window.refresh)

    def toggle_tab(self, index: int) -> None:
        """Open selected drawer tab, or close if the active tab is clicked again."""
        if self.active_tab == index:
            self.active_tab = None
            for btn in self.rail_buttons:
                btn.setChecked(False)
            self.drawer_widget.setVisible(False)
            self.rail.setProperty('open', 'false')
            self.setFixedWidth(self.RAIL_WIDTH + 2)
        else:
            self.active_tab = index
            for i, btn in enumerate(self.rail_buttons):
                btn.setChecked(i == index)
            self.pages.setCurrentIndex(index)
            self.drawer_widget.setVisible(True)
            self.rail.setProperty('open', 'true')
            self.setFixedWidth(self.OPEN_WIDTH)
            if index == 1:
                self.window.refresh_nearest_list()
        self.rail.style().unpolish(self.rail)
        self.rail.style().polish(self.rail)

    def set_route_visible(self, visible: bool) -> None:
        self.route_card.setVisible(visible)
        if not visible:
            self.more_info_btn.setChecked(False)

    def _toggle_route_details(self, checked: bool) -> None:
        self.route_details.setVisible(checked and bool(self.route_details.text()))
        self.more_info_btn.setText('Hide info' if checked else 'More info')

    def _rail_button(self, text: str, icon_path: str) -> QToolButton:
        btn = QToolButton()
        btn.setObjectName('rail_btn')
        btn.setText(text)
        btn.setIcon(QIcon(icon_path))
        btn.setIconSize(QSize(19, 19))
        btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn.setCheckable(True)
        btn.setChecked(False)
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
