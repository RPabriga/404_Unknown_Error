"""main.py - starting point of CreepyPasta Hub (PyQt6 + SQLite + OOP)."""
import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QMessageBox

import config
from database import Database, DatabaseError
from gui import MainWindow
from services import MarketplaceService


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 12))     # bigger than the default so every label is easy to read
    try:
        db = Database(config.DB_FILE)
    except DatabaseError as error:
        QMessageBox.critical(None, "Database error", str(error))
        return 1
    window = MainWindow(MarketplaceService(db))
    window.show()
    code = app.exec()
    db.close()
    return code


if __name__ == "__main__":
    sys.exit(main())