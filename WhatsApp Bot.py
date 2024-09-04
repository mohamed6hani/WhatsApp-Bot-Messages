import sys
import threading
import time
import random
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver import Edge
from openpyxl import load_workbook
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QLineEdit, QProgressBar, QFileDialog, QWidget, QMessageBox, QGroupBox
)
from PyQt6.QtGui import QPalette, QColor, QFont
from PyQt6.QtCore import Qt

class WhatsAppBot:
    def __init__(self, gui):
        self.gui = gui
        self.workbook = None
        self.driver = None

    def upload_sheet(self, file_path):
        try:
            self.workbook = load_workbook(file_path)
            self.gui.log("Sheet uploaded successfully.")
            return True
        except Exception as e:
            self.gui.log(f"Failed to upload sheet: {e}")
            return False

    def connect_to_whatsapp(self):
        try:
            edge_options = EdgeOptions()
            edge_options.use_chromium = True
            edge_service = EdgeService(executable_path="msedgedriver.exe")
            self.driver = Edge(options=edge_options, service=edge_service)
            self.driver.get("https://web.whatsapp.com/")
            self.gui.log("Please scan the QR code to connect to WhatsApp.")
            return True
        except Exception as e:
            self.gui.log(f"Failed to connect to WhatsApp: {e}")
            return False

    def send_messages(self, message_template, min_delay, max_delay):
        if not self.workbook or not self.driver:
            self.gui.log("Please upload a sheet and connect to WhatsApp first.")
            return

        sheet = self.workbook.active
        total_messages = len(list(sheet.iter_rows(min_row=2, values_only=True)))
        count = 0

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, phone_number = row
            message = message_template.format(name=name)

            try:
                search_box = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
                )
                search_box.clear()
                search_box.send_keys(phone_number)
                search_box.send_keys(Keys.RETURN)
            except TimeoutException:
                self.gui.log(f"Timeout while trying to find the search box for {phone_number}")
                continue

            try:
                message_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, '_3Uu1_'))
                )
                message_input.send_keys(message)
                message_input.send_keys(Keys.RETURN)

                count += 1
                self.gui.log(f"Message sent to {phone_number}.")
                progress = (count / total_messages) * 100
                self.gui.update_progress(progress)

                time.sleep(random.uniform(min_delay, max_delay))

            except (NoSuchElementException, TimeoutException) as e:
                self.gui.log(f"Error sending message to {phone_number}: {e}")

            search_box.clear()

        self.gui.log("All messages sent.")
        self.gui.update_progress(100)

class WhatsAppBotGUI(QMainWindow):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.initUI()

    def initUI(self):
        self.setWindowTitle('WhatsApp Web Message Bot')
        self.setGeometry(100, 100, 1400, 600)
        self.setFixedSize(1400,600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QHBoxLayout(self.central_widget)

        # Left side for controls
        self.control_layout = QVBoxLayout()
        self.layout.addLayout(self.control_layout, 1)

        # Right side for log and progress
        self.right_layout = QVBoxLayout()
        self.layout.addLayout(self.right_layout, 2)

        self.create_controls()
        self.create_log_and_progress()

        self.apply_styles()

    def create_controls(self):
        self.file_group = QGroupBox("File Operations")
        self.file_layout = QVBoxLayout()
        self.file_group.setLayout(self.file_layout)

        self.label_file = QLabel("Upload Excel Sheet:")
        self.file_layout.addWidget(self.label_file)

        self.upload_button = QPushButton("Upload Sheet")
        self.upload_button.clicked.connect(self.upload_sheet)
        self.file_layout.addWidget(self.upload_button)

        self.label_uploaded = QLabel("")
        self.file_layout.addWidget(self.label_uploaded)

        self.control_layout.addWidget(self.file_group)

        self.connection_group = QGroupBox("WhatsApp Connection")
        self.connection_layout = QVBoxLayout()
        self.connection_group.setLayout(self.connection_layout)

        self.connect_label = QLabel("Connect to WhatsApp!")
        self.connection_layout.addWidget(self.connect_label)

        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self.connect_to_whatsapp)
        self.connection_layout.addWidget(self.connect_button)

        self.status_label = QLabel("Not connected!")
        self.connection_layout.addWidget(self.status_label)

        self.control_layout.addWidget(self.connection_group)

        self.delay_group = QGroupBox("Delay Settings")
        self.delay_layout = QHBoxLayout()
        self.delay_group.setLayout(self.delay_layout)

        self.label_delay = QLabel("Delay Range (seconds):")
        self.delay_layout.addWidget(self.label_delay)

        self.entry_min_delay = QLineEdit()
        self.entry_min_delay.setPlaceholderText("Min Delay")
        self.delay_layout.addWidget(self.entry_min_delay)

        self.entry_max_delay = QLineEdit()
        self.entry_max_delay.setPlaceholderText("Max Delay")
        self.delay_layout.addWidget(self.entry_max_delay)

        self.control_layout.addWidget(self.delay_group)

        self.message_group = QGroupBox("Message Template")
        self.message_layout = QVBoxLayout()
        self.message_group.setLayout(self.message_layout)

        self.label_message = QLabel("Message:")
        self.message_layout.addWidget(self.label_message)

        self.entry_message = QTextEdit()
        self.message_layout.addWidget(self.entry_message)

        self.send_button = QPushButton("Send Messages")
        self.send_button.clicked.connect(self.send_messages)
        self.message_layout.addWidget(self.send_button)

        self.control_layout.addWidget(self.message_group)

    def create_log_and_progress(self):
        self.progress_group = QGroupBox("Progress")
        self.progress_layout = QVBoxLayout()
        self.progress_group.setLayout(self.progress_layout)

        self.progress = QProgressBar()
        self.progress_layout.addWidget(self.progress)

        self.right_layout.addWidget(self.progress_group)

        self.log_group = QGroupBox("Log")
        self.log_layout = QVBoxLayout()
        self.log_group.setLayout(self.log_layout)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_layout.addWidget(self.log_area)

        self.right_layout.addWidget(self.log_group)

    def apply_styles(self):
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#F0F0F0"))
        palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.black)
        self.setPalette(palette)

        self.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                font-size: 14px;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
            QPushButton:pressed {
                background-color: #004a85;
            }
            QLabel {
                font-size: 14px;
                color: #333;
            }
            QGroupBox{
                color: #000000;
            }
            QTextEdit, QLineEdit {
                font-size: 14px;
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 5px;
            }
            QProgressBar {
                height: 20px;
                border: 1px solid #bbb;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #0078d4;
                width: 20px;
                margin: 1px;
            }
        """)

    def upload_sheet(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Excel File", "", "Excel Files (*.xlsx)")
        if file_path:
            success = self.bot.upload_sheet(file_path)
            if success:
                self.label_uploaded.setText(f"File uploaded: {file_path.split('/')[-1]}")
                QMessageBox.information(self, "Success", "Sheet uploaded successfully.")
            else:
                QMessageBox.critical(self, "Error", "Failed to upload sheet.")

    def connect_to_whatsapp(self):
        threading.Thread(target=self._connect_to_whatsapp_thread).start()

    def _connect_to_whatsapp_thread(self):
        self.log("Connecting to WhatsApp...")
        success = self.bot.connect_to_whatsapp()
        if success:
            self.log("Connected to WhatsApp.")
            self.status_label.setText("Connected!")
        else:
            self.log("Failed to connect to WhatsApp.")
            self.status_label.setText("Not connected!")

    def send_messages(self):
        message_template = self.entry_message.toPlainText()
        try:
            min_delay = float(self.entry_min_delay.text())
            max_delay = float(self.entry_max_delay.text())
            if message_template and min_delay <= max_delay:
                threading.Thread(target=self.bot.send_messages, args=(message_template, min_delay, max_delay)).start()
                self.log("Sending messages...")
            else:
                self.log("Please enter a valid message and delay range.")
        except ValueError:
            self.log("Please enter valid delay values.")

    def log(self, message):
        self.log_area.append(message)

    def update_progress(self, value):
        self.progress.setValue(value)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    bot = WhatsAppBot(None)
    gui = WhatsAppBotGUI(bot)
    bot.gui = gui
    gui.show()
    sys.exit(app.exec())
