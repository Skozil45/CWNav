import time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QDoubleSpinBox, QSplitter, QCheckBox,
    QListWidgetItem, QApplication, QFrame
)

from navigation import FLOORS, Model, Player
from ui.map_view import MapView
from ui.sidebar_panel import SidebarPanel
from ui.styles import apply_card_shadow


class Window(QMainWindow):
    directions = {
        Qt.Key.Key_W: (0, -1), Qt.Key.Key_Up: (0, -1),
        Qt.Key.Key_S: (0, 1), Qt.Key.Key_Down: (0, 1),
        Qt.Key.Key_A: (-1, 0), Qt.Key.Key_Left: (-1, 0),
        Qt.Key.Key_D: (1, 0), Qt.Key.Key_Right: (1, 0)
    }

    def __init__(self):
        super().__init__()
        self.setWindowTitle('CWNav | Ciputra World Surabaya')
        self.resize(1360, 880)
        self.setMinimumSize(820, 620)

        # Core navigation model and simulated player
        self.model = Model()
        self.player = Player(self.model)
        self.destination = None
        self.total_distance = None
        self.viewed_floor = 'ground'
        self.last_time = time.monotonic()
        self.last_results = None
        self.last_detail_refresh = 0.0

        # Build UI layout
        self._init_ui()

        # Connect initial state and loop timer
        self.filter_stores()
        self.refresh()

        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        QTimer.singleShot(0, self.view.reset_view)

    # =========================================================================
    # UI Layout Construction
    # =========================================================================

    def _init_ui(self) -> None:
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(16, 16, 16, 14)
        layout.setSpacing(12)

        splitter = QSplitter()
        layout.addWidget(splitter, 1)

        # Left Rail + Mode Drawer
        self.sidebar = SidebarPanel(self)
        self.sidebar.setMinimumWidth(340)
        splitter.addWidget(self.sidebar)

        # Right Map Workspace
        map_panel = QWidget()
        map_layout = QVBoxLayout(map_panel)
        map_layout.setContentsMargins(4, 0, 0, 0)
        map_layout.setSpacing(10)

        # Workspace Header (Mall Title + Player Pill + Route Preference)
        map_header = QHBoxLayout()
        map_header.setSpacing(12)

        mall_title = QLabel('Ciputra World Surabaya')
        mall_title.setObjectName('mall_title')
        map_header.addWidget(mall_title)

        self.position_label = QLabel('')
        self.position_label.setObjectName('pos_pill')
        self.position_label.setTextFormat(Qt.TextFormat.PlainText)
        map_header.addWidget(self.position_label)

        map_header.addStretch()

        transport_label = QLabel('Route')
        transport_label.setObjectName('caption')
        self.transport = QComboBox()
        self.transport.addItems(['Any connection', 'Lifts only', 'Escalators only'])
        self.transport.setAccessibleName('Route transport preference')
        transport_label.setBuddy(self.transport)
        self.transport.currentIndexChanged.connect(self.change_transport)
        map_header.addWidget(transport_label)
        map_header.addWidget(self.transport)

        map_layout.addLayout(map_header)

        # Floating Map Toolbar Card
        toolbar_card = QFrame()
        toolbar_card.setObjectName('toolbar_card')
        apply_card_shadow(toolbar_card, blur=10, y_offset=2, alpha=14)
        toolbar = QHBoxLayout(toolbar_card)
        toolbar.setContentsMargins(10, 7, 10, 7)
        toolbar.setSpacing(8)

        self.floor = QComboBox()
        self.floor.addItems(list(FLOORS.values()))
        self.floor.setAccessibleName('Viewed floor; does not move player')
        self.floor.currentIndexChanged.connect(self.change_floor)
        toolbar.addWidget(self.floor)

        follow = QPushButton('Follow player')
        follow.clicked.connect(self.show_player)
        toolbar.addWidget(follow)

        self.map_picture = QCheckBox('Map')
        self.map_picture.setChecked(True)
        self.map_picture.toggled.connect(lambda: self.view.apply_visibility())
        toolbar.addWidget(self.map_picture)

        self.network = QCheckBox('Graph')
        self.network.setToolTip('Show shop outlines, shared rails, entry points, route, player and search buffer')
        self.network.setChecked(True)
        self.network.toggled.connect(lambda: self.view.apply_visibility())
        toolbar.addWidget(self.network)

        toolbar.addStretch()

        self.view = MapView(self)

        self.legend_btn = QPushButton('Legend')
        self.legend_btn.setCheckable(True)
        self.legend_btn.toggled.connect(self.view.set_legend_visible)
        toolbar.addWidget(self.legend_btn)

        for text, action in [
            ('+', lambda: self.view.zoom(1.25)),
            ('-', lambda: self.view.zoom(0.8)),
            ('Reset', self.view.reset_view)
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(action)
            toolbar.addWidget(btn)

        map_layout.addWidget(toolbar_card)
        map_layout.addWidget(self.view, 1)

        # Bottom Action Row
        action_row = QHBoxLayout()
        action_row.setSpacing(12)

        self.cross = QPushButton('Use floor connection (E)')
        self.cross.setObjectName('primary_btn')
        self.cross.clicked.connect(self.transition)
        action_row.addWidget(self.cross)

        hint = QLabel('WASD / arrows walk · Drag pan · Scroll zoom · E change floor')
        hint.setObjectName('caption')
        action_row.addWidget(hint)
        action_row.addStretch()

        speed_label = QLabel('Speed')
        speed_label.setObjectName('caption')
        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.5, 20.0)
        self.speed.setSingleStep(0.5)
        self.speed.setDecimals(1)
        self.speed.setValue(12.0)
        self.speed.setSuffix(' m/s')
        self.speed.setAccessibleName('Simulated movement speed in meters per second')
        speed_label.setBuddy(self.speed)
        action_row.addWidget(speed_label)
        action_row.addWidget(self.speed)

        map_layout.addLayout(action_row)

        splitter.addWidget(map_panel)
        splitter.setSizes([360, 960])
        self.setCentralWidget(root)

    # =========================================================================
    # User Action Handlers & Routing Controls
    # =========================================================================

    def filter_stores(self) -> None:
        self.sidebar.stores.clear()
        query = self.sidebar.search.text().casefold().strip()
        for p in sorted(self.model.places, key=lambda p: (p.title, p.floor)):
            if query not in f'{p.title} {p.unit}'.casefold():
                continue
            item = QListWidgetItem(f'{p.title}\n{FLOORS[p.floor]}' + (f' · Unit {p.unit}' if p.unit else ''))
            item.setData(Qt.ItemDataRole.UserRole, p.id)
            item.setToolTip('Approach mapped' if p.entrance else 'Entrance not mapped: routing unavailable')
            self.sidebar.stores.addItem(item)

        if not self.sidebar.stores.count():
            item = QListWidgetItem('No matching stores or facilities')
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.sidebar.stores.addItem(item)

    def select_item(self, item) -> None:
        key = item.data(Qt.ItemDataRole.UserRole)
        if not key:
            return
        self.destination = self.model.by_id[key]
        self.total_distance = self.player.route(self.destination.entrance)[1] if self.destination.entrance else None
        self.refresh()

    def find_nearest_place(self) -> None:
        category = self.sidebar.route_category.currentText()
        place, distance = self.player.nearest_place(category)
        if place is None:
            self.sidebar.nearest_status.setText(f'No reachable destination in {category}.')
            self.sidebar.nearest_status.setVisible(True)
            return
        self.destination = place
        self.total_distance = distance
        self.sidebar.nearest_status.setText(f'{place.title} · {distance:.1f} m')
        self.sidebar.nearest_status.setVisible(True)
        self.show_player()
        self.refresh()
        self.view.setFocus()

    def clear_destination(self) -> None:
        self.destination = None
        self.total_distance = None
        self.sidebar.nearest_status.setVisible(False)
        self.refresh()

    def change_transport(self, index: int) -> None:
        self.player.transport = ('any', 'lift', 'escalator')[index]
        if self.destination and self.destination.entrance:
            self.total_distance = self.player.route(self.destination.entrance)[1]
        self.refresh()

    def change_floor(self, index: int) -> None:
        self.viewed_floor = list(FLOORS)[index]
        self.view.load_floor(self.viewed_floor)
        self.refresh()

    def show_player(self) -> None:
        self.floor.setCurrentIndex(list(FLOORS).index(self.player.floor))
        self.view.reset_view()

    def transition(self) -> None:
        if self.player.transition():
            self.view.keys.clear()
            self.show_player()
            self.refresh()

    # =========================================================================
    # Simulation Game Loop & Real-Time GIS Updates
    # =========================================================================

    def tick(self) -> None:
        now = time.monotonic()
        elapsed = now - self.last_time
        self.last_time = now

        if not self.isActiveWindow():
            self.view.keys.clear()
            return

        dx, dy = 0, 0
        for key in self.view.keys:
            vx, vy = self.directions[key]
            dx, dy = dx + vx, dy + vy

        if isinstance(QApplication.focusWidget(), (QWidget,)) and QApplication.focusWidget() == self.sidebar.search:
            return

        if dx or dy:
            before = self.player.xy
            self.player.move(dx, dy, elapsed, self.speed.value())
            if self.player.xy != before:
                self.view.update_player()
                if now - self.last_detail_refresh >= 0.1 or self.player.target is None:
                    self.refresh()

    def refresh(self, *_) -> None:
        self.last_detail_refresh = time.monotonic()
        path = []
        p = self.destination

        if p:
            if not p.entrance:
                reason = self.model.data.get('unsupported', {}).get(p.id, 'Entrance not mapped.')
                message = f'{p.title}\n{FLOORS[p.floor]} · Routing unavailable: {reason}'
            else:
                path, remaining = self.player.route(p.entrance)
                if not path:
                    message = f'{p.title}\nNo connected route from your position.'
                elif remaining < 0.2:
                    message = f'{p.title}\nArrived at destination.'
                else:
                    total = self.total_distance if self.total_distance is not None else remaining
                    message = f'{p.title}\n{remaining:.1f} m left (of {total:.1f} m)'
                    transitions = [
                        c['name'] for c in self.model.data['connectors']
                        if any({a, b} == {c['a'], c['b']} for a, b in zip(path, path[1:]))
                    ]
                    if transitions:
                        message += '\nVia ' + ', '.join(transitions) + ' (press E)'
            self.sidebar.route_label.setText(message)
            self.sidebar.set_route_visible(True)
        else:
            self.sidebar.set_route_visible(False)

        results, radius = self.model.nearby(
            self.player.xy,
            self.player.floor,
            self.sidebar.category.currentText(),
            self.sidebar.radius.value()
        )
        rows = [(place.id, round(distance, 1)) for distance, place in results]

        if rows != self.last_results:
            selected = self.sidebar.nearby_list.currentItem()
            selected_id = selected.data(Qt.ItemDataRole.UserRole) if selected else None
            self.sidebar.nearby_list.clear()

            for distance, place in results:
                item = QListWidgetItem(
                    f'{place.title}\n{distance:.1f} m' +
                    (' · route unavailable' if not place.entrance else '')
                )
                item.setData(Qt.ItemDataRole.UserRole, place.id)
                self.sidebar.nearby_list.addItem(item)
                if place.id == selected_id:
                    self.sidebar.nearby_list.setCurrentItem(item)

            if not results:
                item = QListWidgetItem('No facilities within radius')
                item.setFlags(Qt.ItemFlag.NoItemFlags)
                self.sidebar.nearby_list.addItem(item)
            self.last_results = rows

        self.sidebar.near_status.setText(f'{FLOORS[self.player.floor]} · {len(results)} within {radius} m')
        connector = self.player.connector()
        self.cross.setEnabled(connector is not None)
        self.cross.setText(f"Use {connector.get('kind', 'escalator')} (E)" if connector else 'Use floor connection (E)')
        self.cross.setToolTip(
            (connector['name'] + '\n' if connector else '') +
            'Available within 3 m along connected walkway.'
        )

        x, y = self.player.xy
        self.position_label.setText(f'{FLOORS[self.player.floor]} · ({x:.1f}, {y:.1f})')
        self.view.redraw(path, results, radius)
