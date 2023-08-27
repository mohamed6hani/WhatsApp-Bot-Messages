import tkinter as tk
from tkinter import filedialog
import random
import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from openpyxl import load_workbook
import pyperclip
import webbrowser

class WhatsAppWebBot:
    def __init__(self, root):
        self.root = root
        self.root.title("WhatsApp Web Message Bot")

        self.label_file = tk.Label(root, text="Upload Excel Sheet:")
        self.label_file.pack(pady=5)

        self.upload_button = tk.Button(root, text="Upload Sheet", command=self.upload_sheet)
        self.upload_button.pack()

        self.label_uploaded = tk.Label(root, text="", fg="green")
        self.label_uploaded.pack()

        self.connect_label = tk.Label(root, text="Connect to WhatsApp!")
        self.connect_label.pack(pady=5)

        self.connect_button = tk.Button(root, text="Connect", command=self.connect_to_whatsapp)
        self.connect_button.pack(pady=5)

        self.status_label = tk.Label(root, text="Not connected!", fg="red")
        self.status_label.pack(pady=10)

        self.label_message = tk.Label(root, text="Message:")
        self.label_message.pack(pady=5)

        self.entry_message = tk.Text(root, wrap="word", width=50, height=8)  # Set wrap option to "word" for word wrapping
        self.entry_message.pack()


        self.workbook = None
        self.file_name = ""
        self.driver = None

        self.send_button = tk.Button(root, text="Send Messages", command=self.send_messages)
        self.send_button.pack(pady=10)


    def upload_sheet(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
        if file_path:
            self.workbook = load_workbook(file_path)
            self.file_name = file_path.split("/")[-1]  # Get the file name from the path
            self.label_uploaded.config(text=f"File uploaded: {self.file_name}")

    def connect_to_whatsapp(self):
        if self.driver is None:
            try:
                self.driver = webdriver.Chrome()  # Use Chrome browser
                self.driver.get("https://web.whatsapp.com/")  # Open WhatsApp Web
                self.status_label.config(text="Connected!", fg="green")
            except Exception as e:
                self.status_label.config(text="Failed to connect!", fg="red")
        else:
            self.status_label.config(text="Connected!", fg="green")

    def send_messages(self):
        if self.workbook is None:
            print("Please upload an Excel sheet.")
            return

        # message = self.entry_message.get()

        message = self.entry_message.get("1.0", "end-1c")


        if not message:
            return

        if self.driver is None:
            print("Please connect to WhatsApp Web first.")
            return

        sheet = self.workbook.active

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, phone_number = row[0], row[1]

            # Search for the contact by name
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
            )
            search_box.clear()  # Clear the search box
            search_box.send_keys(name)
            search_box.send_keys(Keys.RETURN)

            try:
                # Wait for the contact to appear in the chat list
                wait = WebDriverWait(self.driver, 10)
                contact_element = wait.until(EC.presence_of_element_located((By.XPATH, f'//span[@title="{name}"]')))
                contact_element.click()

                # Replace "{name}" in the message with actual name
                modified_message = message.replace("{name}", name)

                # Find the message input field by class name and send the modified message
                message_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, '_3Uu1_'))
                )
                message_input.send_keys(modified_message)

                # Press Enter to send the message
                message_input.send_keys(Keys.RETURN)

                # Wait for the message to be sent
                delay_seconds = random.uniform(1, 5)
                time.sleep(delay_seconds)
            except Exception as e:
                print(f"Error sending message to {name}: {e}")

            # Clear the search box for the next iteration
            search_box.clear()

        print("All messages sent.")


if __name__ == "__main__":
    root = tk.Tk()
    app = WhatsAppWebBot(root)
    root.geometry("600x400")  # Adjust the window height to accommodate the larger message input field
    root.resizable(False, False)  # Disable resizing
    root.mainloop()
