import xml.etree.ElementTree as ET

from PySide6.QtCore import Qt, QPoint, QPointF, QRectF, QSize, QTimer
from PySide6.QtGui import (
    QColor, QPainter, QPainterPath, QPen, QBrush, QImage,
    QPixmap, QFont, QFontMetricsF, QRegion, QIcon
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QGraphicsItem,
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)

from navigation import ROOT
from ui.label_layout import SCALE, shop_regions, fit_label, pixel_box
from ui.styles import (
    ACCENT, PLAYER_COLOR, DEST_COLOR, CONNECTOR_COLOR,
    EXIT_COLOR, GRAPH_COLOR, CLOSE_ICON
)


class MapView(QGraphicsView):
    def __init__(self, window):
        super().__init__()
        self.window = window
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
        self._quality_timer = QTimer(self)
        self._quality_timer.setSingleShot(True)
        self._quality_timer.timeout.connect(lambda: self._set_fast_render(False))
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, True)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontSavePainterState, True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName('Mall map. Arrow keys or WASD to move; drag to pan; wheel to zoom.')
        self._init_grid_background()
        self.keys = set()
        self.overlay = []
        self.floor_items = {}
        self.structure_items = {}
        self.shop_labels = {}
        self.network_item = None
        self.player_item = None
        self.player_halo_item = None
        self.buffer_item = None
        self.svg = None

        self._init_overlays()
        # Preload both floors up front while the splash screen is visible
        self.load_floor('first')
        self.load_floor('ground')

    def _init_grid_background(self) -> None:
        """Create a pre-rendered 20x20 tile brush for fast zero-lag grid rendering."""
        tile = QPixmap(20, 20)
        tile.fill(QColor('#E6EBEF'))
        painter = QPainter(tile)
        painter.setPen(QColor('#D7DFE5'))
        painter.drawLine(0, 0, 20, 0)
        painter.drawLine(0, 0, 0, 20)
        painter.end()
        self.setBackgroundBrush(QBrush(tile))

    def _init_overlays(self) -> None:
        # 1. Floating Coordinates Pill (top-left, ON by default)
        self.coord_pill = QFrame(self)
        self.coord_pill.setObjectName('coord_pill')
        coord_layout = QHBoxLayout(self.coord_pill)
        coord_layout.setContentsMargins(10, 5, 10, 5)
        self.coord_label = QLabel('')
        self.coord_label.setObjectName('caption')
        self.coord_label.setTextFormat(Qt.TextFormat.PlainText)
        coord_layout.addWidget(self.coord_label)
        self.coord_pill.setVisible(False)

        # 2. Floating Map Legend (bottom-right, ON by default)
        self.legend_card = QFrame(self)
        self.legend_card.setObjectName('legend_card')
        layout = QVBoxLayout(self.legend_card)
        layout.setContentsMargins(12, 10, 14, 10)
        layout.setSpacing(6)

        header = QLabel('Map legend')
        header.setObjectName('heading')
        layout.addWidget(header)

        entries = [
            (PLAYER_COLOR, 'You (Player)', False),
            (ACCENT, 'Walking route', False),
            (DEST_COLOR, 'Destination', False),
            (CONNECTOR_COLOR, 'Lift / Escalator', False),
            (EXIT_COLOR, 'Exit', False),
            ('#37474F', 'Store entrance', False),
            (ACCENT, 'Search radius', True),
        ]
        for color, text, ring_only in entries:
            row = QHBoxLayout()
            row.setSpacing(8)
            dot = QLabel()
            dot.setFixedSize(12, 12)
            if ring_only:
                dot.setStyleSheet(
                    f'background: rgba(30, 107, 123, 25); border: 2px solid {color}; border-radius: 6px;'
                )
            else:
                dot.setStyleSheet(f'background: {color}; border: 1.5px solid #FFFFFF; border-radius: 6px;')
            lbl = QLabel(text)
            lbl.setObjectName('caption')
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            layout.addLayout(row)

        self.legend_card.adjustSize()
        self.legend_card.setVisible(False)

        # 3. Dismissible Controls Notification Banner (bottom-left)
        self.notif_banner = QFrame(self)
        self.notif_banner.setObjectName('notif_banner')
        notif_layout = QHBoxLayout(self.notif_banner)
        notif_layout.setContentsMargins(12, 6, 8, 6)
        notif_layout.setSpacing(8)
        notif_text = QLabel('Controls: WASD / arrows walk | Drag pan | Scroll zoom | E change floor')
        notif_text.setObjectName('caption')
        notif_layout.addWidget(notif_text)
        close_btn = QPushButton()
        close_btn.setObjectName('close_btn')
        close_btn.setIcon(QIcon(CLOSE_ICON))
        close_btn.setIconSize(QSize(12, 12))
        close_btn.setFixedSize(22, 22)
        close_btn.setToolTip('Dismiss controls tip')
        close_btn.clicked.connect(lambda: self.notif_banner.setVisible(False))
        notif_layout.addWidget(close_btn)
        self.notif_banner.adjustSize()
        self.notif_banner.setVisible(True)

    def set_coords_text(self, text: str) -> None:
        self.coord_label.setText(text)
        self.coord_pill.adjustSize()
        self._position_overlays()

    def set_coords_visible(self, visible: bool) -> None:
        self.coord_pill.setVisible(visible)
        self._position_overlays()

    def set_legend_visible(self, visible: bool) -> None:
        self.legend_card.setVisible(visible)
        self._position_overlays()

    def _position_overlays(self) -> None:
        margin = 12
        if hasattr(self, 'coord_pill'):
            self.coord_pill.move(margin, margin)
        if hasattr(self, 'legend_card'):
            x = max(margin, self.width() - self.legend_card.width() - margin)
            y = max(margin, self.height() - self.legend_card.height() - margin)
            self.legend_card.move(x, y)
        if hasattr(self, 'notif_banner'):
            y = max(margin, self.height() - self.notif_banner.height() - margin)
            self.notif_banner.move(margin, y)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._position_overlays()

    # =========================================================================
    # Floor Rendering and Label Layout
    # =========================================================================

    def load_floor(self, floor: str) -> None:
        for item in (self.network_item, self.player_item, self.player_halo_item, self.buffer_item):
            if item is not None:
                self.scene().removeItem(item)
        for item in self.overlay:
            self.scene().removeItem(item)
        self.overlay = []
        for item in self.floor_items.values():
            item.hide()
        for item in self.structure_items.values():
            item.hide()
        for labels in self.shop_labels.values():
            for item in labels:
                item.hide()

        if floor not in self.floor_items:
            filename = 'ground-floor.svg' if floor == 'ground' else '1st-floor.svg'
            display_filename = filename.replace('.svg', '-no-units.svg')
            renderer = QSvgRenderer(str(ROOT / 'extracted-maps' / display_filename))
            if not renderer.isValid():
                raise ValueError(f'Invalid SVG: {filename}')

            image = QImage(2100, 1500, QImage.Format.Format_ARGB32_Premultiplied)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            renderer.render(painter, QRectF(0, 0, 2100, 1500))
            painter.end()

            item = QGraphicsPixmapItem(QPixmap.fromImage(image))
            item.setScale(0.2)
            item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
            self.scene().addItem(item)
            self.floor_items[floor] = item

            structure = ET.parse(ROOT / 'extracted-maps' / filename).getroot()
            shop_ids = []
            for index, element in enumerate(structure.iter()):
                if element.get('fill') == '#7c7e70':
                    element.set('id', f'shop-{index}')
                    shop_ids.append(f'shop-{index}')

            shop_renderer = QSvgRenderer(ET.tostring(structure))
            regions = shop_regions(shop_renderer, shop_ids)
            self.shop_labels[floor] = self.make_shop_labels(floor, regions)

            for element in structure.iter():
                tag_name = element.tag.rsplit('}', 1)[-1]
                if tag_name in ('path', 'rect', 'polygon', 'polyline', 'circle', 'ellipse', 'text', 'image', 'use', 'line'):
                    if element.get('fill') in ('#7c7e70', '#697884'):
                        element.set('fill', 'none')
                        element.set('stroke', GRAPH_COLOR)
                        element.set('stroke-width', '0.35')
                    else:
                        element.set('display', 'none')

            renderer = QSvgRenderer(ET.tostring(structure))
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            renderer.render(painter, QRectF(0, 0, 2100, 1500))
            painter.end()

            outline = QGraphicsPixmapItem(QPixmap.fromImage(image))
            outline.setScale(0.2)
            outline.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
            outline.setZValue(0.1)
            self.scene().addItem(outline)
            self.structure_items[floor] = outline

        self.svg = self.floor_items[floor]
        self.svg.setVisible(self.window.map_picture.isChecked())
        self.structure_items[floor].setVisible(self.window.network.isChecked())
        for item in self.shop_labels[floor]:
            item.setVisible(self.window.network.isChecked())

        self.network_item = None

        halo_color = QColor(PLAYER_COLOR)
        halo_color.setAlpha(45)
        self.player_halo_item = self.scene().addEllipse(
            QRectF(-3.4, -3.4, 6.8, 6.8), QPen(Qt.PenStyle.NoPen), QBrush(halo_color)
        )
        self.player_halo_item.setZValue(9)

        person = QPainterPath()
        person.addEllipse(QRectF(-0.9, -8, 1.8, 1.8))
        for x, y, width, height, radius in (
            (-1.8, -5.9, 3.6, 2.1, 0.9),
            (-1.0, -5.0, 2.0, 3.0, 0.3),
            (-1.8, -4.8, 0.65, 2.8, 0.325),
            (1.15, -4.8, 0.65, 2.8, 0.325),
            (-1.0, -2.8, 0.8, 2.8, 0.4),
            (0.2, -2.8, 0.8, 2.8, 0.4),
        ):
            part = QPainterPath()
            part.addRoundedRect(QRectF(x, y, width, height), radius, radius)
            person = person.united(part)
        self.player_item = self.scene().addPath(
            person, QPen(QColor('white'), 0.25), QBrush(QColor(PLAYER_COLOR))
        )
        self.player_item.setScale(1.25)
        self.player_item.setToolTip('You are here (simulated)')
        self.player_item.setZValue(10)

        brush = QColor(ACCENT)
        brush.setAlpha(20)
        pen_color = QColor(ACCENT)
        pen_color.setAlpha(185)
        self.buffer_item = self.scene().addEllipse(QRectF(), QPen(pen_color, 0.45), QBrush(brush))
        self.buffer_item.setZValue(1)

        self.setSceneRect(QRectF(0, 0, 420, 300))
        self.reset_view()

    def make_shop_labels(self, floor: str, regions: list) -> list:
        artwork = self.floor_items[floor].pixmap().toImage()
        font = QFont('Segoe UI', 24, QFont.Weight.DemiBold)
        metrics = QFontMetricsF(font)
        groups = {}

        for place in self.window.model.places:
            if place.floor != floor or place.category not in ('Stores', 'Dining'):
                continue
            point = QPoint(round(place.xy[0] * SCALE), round(place.xy[1] * SCALE))
            candidates = [i for i, region in enumerate(regions) if region.contains(point)]
            key = min(candidates, key=lambda i: regions[i].boundingRect().width() * regions[i].boundingRect().height()) if candidates else place.id
            groups.setdefault(key, []).append(place)

        labels = []
        for key, places in groups.items():
            region = regions[key] if isinstance(key, int) else QRegion(pixel_box(QPointF(*places[0].xy), 12, 6))
            title = ' / '.join(p.title for p in places)
            path, scale, center = fit_label(title, region, font, metrics, places[0].xy)
            text = self.scene().addPath(path)
            size = text.boundingRect()
            text.setScale(scale)
            box = QRectF(0, 0, size.width() * scale + 0.6, size.height() * scale + 0.4)
            label = self.scene().addRect(box, QPen(Qt.PenStyle.NoPen), QBrush(Qt.BrushStyle.NoBrush))
            label.setPos(center - box.center())
            label.setZValue(5)
            units = ', '.join(p.unit for p in places if p.unit)
            label.setToolTip(title + (f'\nUnit {units}' if units else '') + '\nPosition inferred from the source map and directory')
            samples = [
                artwork.pixelColor(
                    max(0, min(artwork.width() - 1, int((center.x() + dx) * 5))),
                    max(0, min(artwork.height() - 1, int((center.y() + dy) * 5)))
                ).lightnessF()
                for dx, dy in ((0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1))
            ]
            label.setData(0, sorted(samples)[2] < 0.55)
            label.setData(1, region)
            label.setData(2, isinstance(key, int))
            text.setParentItem(label)
            text.setPos(0.3 - size.left() * scale, 0.2 - size.top() * scale)
            labels.append(label)
        return labels

    # =========================================================================
    # Navigation Viewport Controls & Keyboard / Mouse Events
    # =========================================================================

    def reset_view(self) -> None:
        self.fitInView(self.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def zoom(self, factor: float) -> None:
        current = self.transform().m11()
        if 0.5 <= current * factor <= 30:
            self.scale(factor, factor)

    def _set_fast_render(self, fast: bool) -> None:
        """Drop smooth filtering during active drag/zoom, then restore sharp quality."""
        mode = Qt.TransformationMode.FastTransformation if fast else Qt.TransformationMode.SmoothTransformation
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, not fast)
        for group in (self.floor_items, self.structure_items):
            for item in group.values():
                item.setTransformationMode(mode)
        if fast:
            self._quality_timer.start(140)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._set_fast_render(True)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._quality_timer.start(140)
        super().mouseMoveEvent(event)

    def wheelEvent(self, event) -> None:
        self._set_fast_render(True)
        self.zoom(1.2 if event.angleDelta().y() > 0 else 1 / 1.2)
        event.accept()

    def keyPressEvent(self, event) -> None:
        if event.key() in self.window.directions:
            self.keys.add(event.key())
            event.accept()
        elif event.key() == Qt.Key.Key_E:
            if not event.isAutoRepeat():
                self.window.transition()
            event.accept()
        else:
            super().keyPressEvent(event)

    def keyReleaseEvent(self, event) -> None:
        if not event.isAutoRepeat():
            self.keys.discard(event.key())
        super().keyReleaseEvent(event)

    def focusOutEvent(self, event) -> None:
        self.keys.clear()
        super().focusOutEvent(event)

    # =========================================================================
    # Drawing Primitives & Overlay Redraw
    # =========================================================================

    def line(self, points: list, color: str, width: float, dashed: bool = False) -> None:
        path = QPainterPath(QPointF(*points[0]))
        for xy in points[1:]:
            path.lineTo(QPointF(*xy))

        halo_color = QColor(color)
        halo_color.setAlpha(45)
        halo_pen = QPen(halo_color, width * 2.1)
        halo_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        halo_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        halo_item = self.scene().addPath(path, halo_pen)
        halo_item.setZValue(6)
        self.overlay.append(halo_item)

        pen = QPen(QColor(color), width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        if dashed:
            pen.setStyle(Qt.PenStyle.DashLine)
        item = self.scene().addPath(path, pen)
        item.setZValue(7)
        self.overlay.append(item)

    def marker(self, xy: tuple, color: str, size: float, tooltip: str) -> None:
        ring_color = QColor(color)
        ring_color.setAlpha(48)
        ring_size = size * 1.55
        ring = self.scene().addEllipse(
            xy[0] - ring_size, xy[1] - ring_size, ring_size * 2, ring_size * 2,
            QPen(Qt.PenStyle.NoPen), QBrush(ring_color)
        )
        ring.setZValue(7.5)
        self.overlay.append(ring)

        item = self.scene().addEllipse(
            xy[0] - size, xy[1] - size, size * 2, size * 2,
            QPen(QColor('white'), 0.65), QBrush(QColor(color))
        )
        item.setToolTip(tooltip)
        item.setZValue(8)
        self.overlay.append(item)

    def redraw(self, path: list, results: list, radius: float) -> None:
        for item in self.overlay:
            self.scene().removeItem(item)
        self.overlay.clear()

        w = self.window
        floor = w.viewed_floor

        if self.network_item is None:
            network_path = QPainterPath()
            for a, b, line in w.model.edges:
                if w.model.nodes[a]['floor'] == floor:
                    network_path.moveTo(QPointF(*w.model.nodes[a]['xy']))
                    network_path.lineTo(QPointF(*w.model.nodes[b]['xy']))
            shop_points = QPainterPath()
            for node_id in set(w.model.data['entrances'].values()):
                node = w.model.nodes[node_id]
                if node['floor'] == floor:
                    shop_points.addEllipse(QPointF(*node['xy']), 1.2, 1.2)
            pen = QPen(QColor(GRAPH_COLOR), 0.6)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            self.network_item = self.scene().addPath(network_path, pen)
            points_item = self.scene().addPath(
                shop_points, QPen(QColor('#37474F'), 0.55), QBrush(QColor('#37474F'))
            )
            points_item.setParentItem(self.network_item)

        self.network_item.setVisible(w.network.isChecked())
        r = radius / w.model.scale
        self.buffer_item.setRect(-r, -r, 2 * r, 2 * r)

        if path:
            if w.player.floor == floor:
                self.line([w.player.xy, w.model.nodes[path[0]]['xy']], ACCENT, 1.65)
            for a, b in zip(path, path[1:]):
                na, nb = w.model.nodes[a], w.model.nodes[b]
                if na['floor'] == nb['floor'] == floor:
                    self.line([na['xy'], nb['xy']], ACCENT, 1.65)

        for place in w.model.places:
            if place.category == 'Exit' and place.floor == floor:
                self.marker(place.xy, EXIT_COLOR, 2.2, place.title)

        if w.destination and w.destination.floor == floor:
            xy = w.model.nodes[w.destination.entrance]['xy'] if w.destination.entrance else w.destination.xy
            self.marker(xy, DEST_COLOR, 2.8, 'Destination: ' + w.destination.title)

        for c in w.model.data['connectors']:
            for node in [c['a'], c['b']]:
                if w.model.nodes[node]['floor'] == floor:
                    self.marker(w.model.nodes[node]['xy'], CONNECTOR_COLOR, 2.2, c['name'])

        self.update_player()
        self.apply_visibility()

    def apply_visibility(self) -> None:
        visible = self.window.network.isChecked()
        self.svg.setVisible(self.window.map_picture.isChecked())
        self.structure_items[self.window.viewed_floor].setVisible(visible)
        for item in self.shop_labels[self.window.viewed_floor]:
            item.setVisible(visible)
            light_text = self.window.map_picture.isChecked() and item.data(0)
            text = item.childItems()[0]
            text.setBrush(QBrush(QColor('#ffffff' if light_text else '#263238')))
            text.setPen(QPen(QColor('#263238' if light_text else '#ffffff'), 0.35))
        if self.network_item is not None:
            self.network_item.setVisible(visible)
        for item in self.overlay:
            item.setVisible(visible)
        self.update_player()

    def update_player(self) -> None:
        player = self.window.player
        visible = self.window.network.isChecked() and player.floor == self.window.viewed_floor
        for item in (self.player_item, self.player_halo_item, self.buffer_item):
            item.setVisible(visible)
            item.setPos(QPointF(*player.xy))
