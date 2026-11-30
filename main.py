import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QMessageBox, QVBoxLayout, QWidget
)

from ui.styles import LOGO_ICON, STYLE
from ui.main_window import Window


def _light_palette() -> QPalette:
    """Force a clean light palette so OS dark mode does not darken popups."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#ECEFF1'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Base, QColor('#FFFFFF'))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor('#F5F8FA'))
    palette.setColor(QPalette.ColorRole.Text, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Button, QColor('#FFFFFF'))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Highlight, QColor('#E4F1F4'))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#1E6B7B'))
    return palette


def _build_splash() -> QWidget:
    """Create a clean frameless rounded splash screen."""
    wrapper = QWidget()
    wrapper.setWindowFlags(
        Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
    )
    wrapper.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
    wrapper.setWindowTitle('CWNav')

    outer = QVBoxLayout(wrapper)
    outer.setContentsMargins(8, 8, 8, 8)

    card = QFrame()
    card.setObjectName('splash_card')
    row = QHBoxLayout(card)
    row.setContentsMargins(24, 20, 28, 20)
    row.setSpacing(16)

    logo = QSvgWidget(LOGO_ICON)
    logo.setFixedSize(44, 44)
    logo.setStyleSheet('background: transparent;')
    row.addWidget(logo)

    col = QVBoxLayout()
    col.setSpacing(3)
    title = QLabel('CWNav')
    title.setObjectName('mall_title')
    subtitle = QLabel('Loading maps and directory...')
    subtitle.setObjectName('caption')
    col.addWidget(title)
    col.addWidget(subtitle)
    row.addLayout(col)

    outer.addWidget(card)
    wrapper.adjustSize()
    return wrapper


def main() -> int:
    app = QApplication(sys.argv)
    app.setEffectEnabled(Qt.UIEffect.UI_AnimateCombo, False)
    app.setStyle('Fusion')
    app.setPalette(_light_palette())
    app.setWindowIcon(QIcon(LOGO_ICON))
    app.setStyleSheet(STYLE)

    loading = _build_splash()
    loading.show()
    app.processEvents()

    try:
        window = Window()
    except (OSError, ValueError, KeyError, TypeError) as error:
        loading.close()
        QMessageBox.critical(
            None,
            'CWNav could not load',
            f'Check the bundled maps and data/navigation-data.json.\n\n{error}'
        )
        return 1

    loading.close()
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
