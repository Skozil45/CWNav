import sys
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox

from ui.styles import LOGO_ICON, STYLE
from ui.main_window import Window


def _light_palette() -> QPalette:
    """Force a clean light palette so OS dark mode does not darken QComboBox popups."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#ECEFF1'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Base, QColor('#FFFFFF'))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor('#F5F8FA'))
    palette.setColor(QPalette.ColorRole.Text, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Button, QColor('#FFFFFF'))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor('#263238'))
    palette.setColor(QPalette.ColorRole.Highlight, QColor('#E4F1F4'))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#154E5A'))
    return palette


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setPalette(_light_palette())
    app.setWindowIcon(QIcon(LOGO_ICON))
    app.setStyleSheet(STYLE)

    loading = QLabel('Loading CWNav maps and directory...')
    loading.setWindowTitle('CWNav')
    loading.setMargin(24)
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
