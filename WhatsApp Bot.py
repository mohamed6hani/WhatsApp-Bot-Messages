import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import threading
import time
from tkinter import ttk, filedialog, messagebox, Canvas, Scrollbar
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver import Edge
from openpyxl import load_workbook
import random
from selenium.common.exceptions import NoSuchElementException, TimeoutException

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
            print("Connecting to WhatsApp...")
            edge_options = EdgeOptions()
            edge_options.use_chromium = True  # Use Chromium engine for Edge
            edge_service = EdgeService(executable_path="msedgedriver.exe")
            self.driver = Edge(options=edge_options, service=edge_service)
            self.driver.get("https://web.whatsapp.com/")
            self.gui.log("Please scan the QR code to connect to WhatsApp.")
            print("WhatsApp Web opened in Edge.")
            return True
        except Exception as e:
            self.gui.log(f"Failed to connect to WhatsApp: {e}")
            print(f"Failed to connect to WhatsApp: {e}")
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

            # Search for the contact by phone number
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
                # Find the message input field by class name and send the modified message
                message_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, '_3Uu1_'))
                )

                # Press Enter to send the message
                message_input.send_keys(message)
                message_input.send_keys(Keys.RETURN)

                count += 1
                self.gui.log(f"Message sent to {phone_number}.")
                progress = (count / total_messages) * 100
                self.gui.update_progress(progress)

                # Wait for a random time between min_delay and max_delay
                time.sleep(random.uniform(min_delay, max_delay))

            except (NoSuchElementException, TimeoutException) as e:
                self.gui.log(f"Error sending message to {phone_number}: {e}")

            # Clear the search box for the next iteration
            search_box.clear()

        self.gui.log("All messages sent.")
        self.gui.update_progress(100)

class FancyButton(tk.Canvas):
    def __init__(self, parent, text="", command=None, **kwargs):
        super().__init__(parent, height=40, width=150, highlightthickness=0, **kwargs)
        self.command = command
        self.is_pressed = False
        self.button = self.create_rectangle(10, 10, 140, 40, outline="", fill="#4CAF50", tags="button")
        self.text = self.create_text(75, 25, text=text, font=('Arial', 12), fill="white", tags="button")
        self.tag_bind("button", "<ButtonPress-1>", self.on_press)
        self.tag_bind("button", "<ButtonRelease-1>", self.on_release)
        self.tag_bind("button", "<Enter>", self.on_enter)
        self.tag_bind("button", "<Leave>", self.on_leave)

    def on_press(self, event):
        self.is_pressed = True
        self.move("button", 0, 2)
        self.itemconfig(self.button, fill="#45a049")

    def on_release(self, event):
        if self.is_pressed:
            self.is_pressed = False
            self.move("button", 0, -2)
            self.itemconfig(self.button, fill="#4CAF50")
            if self.command:
                self.command()

    def on_enter(self, event):
        if not self.is_pressed:
            self.itemconfig(self.button, fill="#5cb85c")

    def on_leave(self, event):
        if not self.is_pressed:
            self.itemconfig(self.button, fill="#4CAF50")

class WhatsAppBotGUI(tk.Tk):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.title("WhatsApp Web Message Bot")
        self.geometry("600x800")
        self.resizable(True, True)
        self.configure(bg='#f0f0f0')

        # Creating a Scrollbar
        self.scrollbar = Scrollbar(self, orient="vertical")
        self.scrollbar.pack(side="right", fill="y")

        # Creating a Canvas
        self.canvas = Canvas(self, yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.canvas.yview)

        # Creating a Frame inside the Canvas
        self.frame = tk.Frame(self.canvas)
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.frame, anchor="nw")

        # Binding the configure event to update the scrollregion
        self.frame.bind("<Configure>", self.on_frame_configure)

        self.create_widgets()

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.itemconfig(self.canvas_frame, width=self.canvas.winfo_width())
    
    def create_widgets(self):
        # Label for uploading Excel sheet
        self.label_file = tk.Label(self.frame, text="Upload Excel Sheet:", bg='#f0f0f0', font=('Arial', 12))
        self.label_file.pack(pady=5)

        # FancyButton to upload Excel sheet
        self.upload_button = FancyButton(self.frame, text="Upload Sheet", command=self.upload_sheet, bg='#f0f0f0')
        self.upload_button.pack(pady=10)

        # Label to display the uploaded file name
        self.label_uploaded = tk.Label(self.frame, text="", fg="green", bg='#f0f0f0', font=('Arial', 12))
        self.label_uploaded.pack()

        # Label for connecting to WhatsApp
        self.connect_label = tk.Label(self.frame, text="Connect to WhatsApp!", bg='#f0f0f0', font=('Arial', 12))
        self.connect_label.pack(pady=5)

        # FancyButton to connect to WhatsApp
        self.connect_button = FancyButton(self.frame, text="Connect", command=self.connect_to_whatsapp, bg='#f0f0f0')
        self.connect_button.pack(pady=10)

        # Label to display connection status
        self.status_label = tk.Label(self.frame, text="Not connected!", fg="red", bg='#f0f0f0', font=('Arial', 12))
        self.status_label.pack(pady=10)
        
        # Label for delay range
        self.label_delay = tk.Label(self.frame, text="Delay Range (seconds):", bg='#f0f0f0', font=('Arial', 12))
        self.label_delay.pack(pady=5)

        # Entry for minimum delay
        self.entry_min_delay = tk.Entry(self.frame, width=5, font=('Arial', 12))
        self.entry_min_delay.pack(padx=(0, 10))
        self.entry_min_delay.insert(0, "1")  # Default value

        # Entry for maximum delay
        self.entry_max_delay = tk.Entry(self.frame, width=5, font=('Arial', 12))
        self.entry_max_delay.pack(padx=(0, 10))
        self.entry_max_delay.insert(0, "5")  # Default value

        # Label for message input
        self.label_message = tk.Label(self.frame, text="Message:", bg='#f0f0f0', font=('Arial', 12))
        self.label_message.pack(pady=5)

        # Text box for message input
        self.entry_message = tk.Text(self.frame, wrap="word", width=50, height=8, font=('Arial', 12), padx=10, pady=10)
        self.entry_message.pack(pady=10)
        
        # FancyButton to send messages
        self.send_button = FancyButton(self.frame, text="Send Messages", command=self.send_messages, bg='#f0f0f0')
        self.send_button.pack(pady=10)

        # Progress bar to show progress of message sending
        self.progress = ttk.Progressbar(self.frame, mode='determinate')
        self.progress.pack(fill=tk.X, padx=10, pady=10)

        # Text box for logging
        self.log_area = ScrolledText(self.frame, state='disabled', height=10, font=('Arial', 12), padx=10, pady=10)
        self.log_area.pack(fill=tk.BOTH, padx=10, pady=10)
        
    def upload_sheet(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
        if file_path:
            success = self.bot.upload_sheet(file_path)
            if success:
                self.label_uploaded.config(text=f"File uploaded: {file_path.split('/')[-1]}")
                messagebox.showinfo("Success", "Sheet uploaded successfully.")
            else:
                messagebox.showerror("Error", "Failed to upload sheet.")

    def connect_to_whatsapp(self):
        threading.Thread(target=self._connect_to_whatsapp_thread).start()

    def _connect_to_whatsapp_thread(self):
        self.log("Connecting to WhatsApp...")
        success = self.bot.connect_to_whatsapp()
        if success:
            self.log("Connected to WhatsApp.")
            self.status_label.config(text="Connected!", fg="green")
        else:
            self.log("Failed to connect to WhatsApp.")
            self.status_label.config(text="Not connected!", fg="red")

    def send_messages(self):
        message_template = self.entry_message.get("1.0", "end-1c")
        min_delay = float(self.entry_min_delay.get())
        max_delay = float(self.entry_max_delay.get())
        if message_template and min_delay <= max_delay:
            threading.Thread(target=self.bot.send_messages, args=(message_template, min_delay, max_delay)).start()
            self.log("Sending messages...")
        else:
            self.log("Please enter a valid message and delay range.")


    def log(self, message):
        self.log_area.configure(state='normal')
        self.log_area.insert(tk.END, message + '\n')
        self.log_area.configure(state='disabled')
        self.log_area.yview(tk.END)

    def update_progress(self, value):
        self.progress['value'] = value

if __name__ == "__main__":
    bot = WhatsAppBot(None)
    gui = WhatsAppBotGUI(bot)
    bot.gui = gui
    gui.mainloop()
