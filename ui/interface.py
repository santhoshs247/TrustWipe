"""
TrustWipe Main GUI
Built with PyQt6. This is a working skeleton — drive detection works
on any OS (with full detail on Linux); the wipe button currently runs
in DRY RUN mode only, which prints the command that *would* run
without touching any disk. Flip dry_run to False only inside the real
TrustWipe Linux environment, on a disposable test drive.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QComboBox, QMessageBox,
    QLineEdit, QProgressBar
)

from engine.detect import list_drives
from engine.wipe import wipe_drive, WipeError
from database.db import init_db


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TrustWipe — Secure Data Sanitization")
        self.setMinimumSize(700, 450)

        init_db()

        self.drives = []
        self._build_ui()
        self.refresh_drives()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout()

        title = QLabel("TrustWipe")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Device", "Type", "Size", "Model"])
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        refresh_btn = QPushButton("Refresh Drives")
        refresh_btn.clicked.connect(self.refresh_drives)
        btn_row.addWidget(refresh_btn)

        self.method_combo = QComboBox()
        self.method_combo.addItems(["hdd", "sata_ssd", "nvme"])
        btn_row.addWidget(self.method_combo)
        layout.addLayout(btn_row)

        confirm_row = QHBoxLayout()
        confirm_row.addWidget(QLabel("Type the device path to confirm (e.g. /dev/sdb):"))
        self.confirm_input = QLineEdit()
        confirm_row.addWidget(self.confirm_input)
        layout.addLayout(confirm_row)

        self.wipe_btn = QPushButton("START SECURE WIPE  (currently: DRY RUN)")
        self.wipe_btn.setStyleSheet(
            "background-color: #b00020; color: white; font-weight: bold; padding: 8px;"
        )
        self.wipe_btn.clicked.connect(self.start_wipe)
        layout.addWidget(self.wipe_btn)

        self.progress = QProgressBar()
        layout.addWidget(self.progress)

        self.status_label = QLabel("Status: Idle")
        layout.addWidget(self.status_label)

        central.setLayout(layout)
        self.setCentralWidget(central)

    def refresh_drives(self):
        self.drives = list_drives()
        self.table.setRowCount(len(self.drives))
        for row, d in enumerate(self.drives):
            self.table.setItem(row, 0, QTableWidgetItem(str(d.get("device", "N/A"))))
            self.table.setItem(row, 1, QTableWidgetItem(str(d.get("type", "N/A"))))
            self.table.setItem(row, 2, QTableWidgetItem(str(d.get("size", "N/A"))))
            self.table.setItem(row, 3, QTableWidgetItem(str(d.get("model", "N/A"))))
        self.status_label.setText(f"Status: Found {len(self.drives)} drive(s)")

    def start_wipe(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "No Drive Selected", "Please select a drive from the table first.")
            return

        row = selected_rows[0].row()
        device_info = self.drives[row]
        device_path = device_info.get("device")
        confirm_text = self.confirm_input.text().strip()

        reply = QMessageBox.question(
            self, "Confirm Wipe",
            f"This is currently running in DRY RUN mode (no data will be touched).\n\n"
            f"Target device: {device_path}\n"
            f"Method: {self.method_combo.currentText()}\n\n"
            f"Proceed?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            result = wipe_drive(
                device=device_path,
                drive_type=self.method_combo.currentText(),
                confirm_device=confirm_text,
                dry_run=True,  # Safety default — change only in the real Linux boot environment
            )
            self.status_label.setText(f"Status: Wipe command prepared (dry run) for {device_path}")
            QMessageBox.information(self, "Dry Run Complete", f"Command preview:\n{result}")
        except WipeError as e:
            QMessageBox.critical(self, "Wipe Error", str(e))
