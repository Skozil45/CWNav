from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QPushButton, QComboBox, QSpinBox, QToolButton,
    QSizePolicy, QFrame
)
from navigation import CATEGORIES
from ui.styles import apply_card_shadow


class SidebarPanel(QWidget):
    """Encapsulates store search, route selection, and nearby facilities."""

    def __init__(self, window):
        super().__init__()
        self.window = window

        side = QVBoxLayout(self)
        side.setContentsMargins(4, 6, 12, 8)
        side.setSpacing(12)

        # Card 1: Store & Facility Search
        search_card, search_card_layout = self._card(side)
        search_section = self._accordion(search_card_layout, 'Find a store or facility', True)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Name or unit number, e.g. Fore or 53')
        self.search.setAccessibleName('Search stores by name or unit number')
        search_section.addWidget(self.search)

        self.stores = QListWidget()
        self.stores.setAccessibleName('Search results; Enter selects a destination')
        self.stores.setFixedHeight(210)
        search_section.addWidget(self.stores)

        # Card 2: Active Route & Nearest Finder
        route_card, route_card_layout = self._card(side)
        route_card_layout.addWidget(self._heading('YOUR ROUTE'))

        self.route_label = self._label('Choose a destination to plan a route.')
        self.route_label.setObjectName('route_box')
        route_card_layout.addWidget(self.route_label)

        nearest_section = self._accordion(route_card_layout, 'Nearest by walking route')
        self.route_category = QComboBox()
        self.route_category.addItems(CATEGORIES)
        self.route_category.setCurrentText('Dining')
        self.route_category.setAccessibleName('Category for shortest walking route')
        nearest_section.addWidget(self.route_category)

        self.find_nearest = QPushButton('Find nearest')
        self.find_nearest.setObjectName('primary_btn')
        self.find_nearest.clicked.connect(self.window.find_nearest_place)
        nearest_section.addWidget(self.find_nearest)

        self.nearest_status = self._label('Across both floors. Uses route preference, not nearby radius.')
        self.nearest_status.setObjectName('caption')
        nearest_section.addWidget(self.nearest_status)

        # Card 3: Nearby Facilities (Buffer Analysis)
        nearby_card, nearby_card_layout = self._card(side)
        nearby_section = self._accordion(nearby_card_layout, 'Nearby on your floor')
        self.category = QComboBox()
        self.category.addItems(CATEGORIES)
        self.category.setAccessibleName('Facility category')
        self.category.setCurrentText('Dining')
        nearby_section.addWidget(self.category)

        radius_row = QHBoxLayout()
        radius_label = QLabel('Search radius')
        self.radius = QSpinBox()
        self.radius.setRange(5, 60)
        self.radius.setValue(20)
        self.radius.setSuffix(' m')
        self.radius.setAccessibleName('Search radius in meters')
        radius_label.setBuddy(self.radius)
        radius_row.addWidget(radius_label)
        radius_row.addWidget(self.radius)
        nearby_section.addLayout(radius_row)

        # Unified nearby card: header bar + list widget
        nearby_box = QVBoxLayout()
        nearby_box.setSpacing(0)

        self.near_status = QLabel('')
        self.near_status.setObjectName('near_header')
        self.near_status.setTextFormat(Qt.TextFormat.PlainText)
        nearby_box.addWidget(self.near_status)

        self.nearby_list = QListWidget()
        self.nearby_list.setObjectName('nearby_list')
        self.nearby_list.setAccessibleName('Nearby facilities; Enter selects a destination')
        self.nearby_list.setFixedHeight(170)
        nearby_box.addWidget(self.nearby_list)

        nearby_section.addLayout(nearby_box)

        side.addStretch()

        clear_btn = QPushButton('Clear destination')
        clear_btn.setObjectName('ghost_btn')
        clear_btn.clicked.connect(self.window.clear_destination)
        side.addWidget(clear_btn)

        self._wire_signals()

    def _wire_signals(self) -> None:
        self.search.textChanged.connect(self.window.filter_stores)
        self.stores.itemClicked.connect(self.window.select_item)
        self.stores.itemActivated.connect(self.window.select_item)
        self.nearby_list.itemClicked.connect(self.window.select_item)
        self.nearby_list.itemActivated.connect(self.window.select_item)
        self.category.currentTextChanged.connect(self.window.refresh)
        self.radius.valueChanged.connect(self.window.refresh)

    def _card(self, parent_layout: QVBoxLayout) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName('card')
        apply_card_shadow(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)
        parent_layout.addWidget(card)
        return card, layout

    def _accordion(self, parent_layout: QVBoxLayout, title: str, expanded: bool = False) -> QVBoxLayout:
        header = QToolButton()
        header.setObjectName('accordion')
        header.setText(title)
        header.setCheckable(True)
        header.setChecked(expanded)
        header.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        header.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
        header.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        header.setAccessibleName(title)
        header.setToolTip('Expand or collapse this section')
        body = QWidget()
        body.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        content = QVBoxLayout(body)
        content.setContentsMargins(2, 6, 2, 2)
        content.setSpacing(8)
        body.setVisible(expanded)
        header.toggled.connect(body.setVisible)
        header.toggled.connect(lambda checked: header.setArrowType(
            Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow))
        parent_layout.addWidget(header)
        parent_layout.addWidget(body)
        return content

    def _heading(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.TextFormat.PlainText)
        lbl.setWordWrap(True)
        lbl.setObjectName('heading')
        return lbl

    def _label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.TextFormat.PlainText)
        lbl.setWordWrap(True)
        return lbl
