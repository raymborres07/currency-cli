import tkinter as tk
from tkinter import ttk, messagebox
import requests
from datetime import datetime

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Global Currency Converter Pro")
        self.root.geometry("450x550")
        self.root.resizable(False, False)
        
        # --- THEME CONFIGURATION ---
        self.is_dark_mode = False
        self.colors = {
            "light": {"bg": "#f0f0f0", "fg": "#333", "card": "#ffffff", "btn": "#4CAF50", "text_sec": "#666"},
            "dark":  {"bg": "#2d2d2d", "fg": "#ffffff", "card": "#3d3d3d", "btn": "#66bb6a", "text_sec": "#aaaaaa"}
        }

        # API Configuration
        self.api_url = "https://api.exchangerate-api.com/v4/latest/USD"
        
        # Fetch currencies
        self.currency_list = self.fetch_currency_codes()

        # Build UI
        self.create_widgets()
        
        # Apply initial theme
        self.apply_theme()

    def fetch_currency_codes(self):
        try:
            response = requests.get(self.api_url)
            data = response.json()
            return sorted(list(data['rates'].keys()))
        except:
            return ["USD", "EUR", "JPY", "PHP", "GBP", "CAD"]

    def create_widgets(self):
        # Main container to make background color changing easy
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        # --- HEADER ---
        self.header_label = tk.Label(self.main_frame, text="Currency Converter", font=("Helvetica", 18, "bold"))
        self.header_label.pack(pady=20)
        
        # --- DARK MODE TOGGLE ---
        self.theme_btn = tk.Button(self.main_frame, text="🌙 Dark Mode", command=self.toggle_theme, font=("Arial", 8))
        self.theme_btn.place(x=350, y=20) # Absolute positioning for the toggle

        # --- CARD FRAME (The white box in the middle) ---
        self.card = tk.Frame(self.main_frame, bd=1, relief="flat")
        self.card.pack(pady=10, padx=30, fill="x")

        # Amount
        tk.Label(self.card, text="Amount", font=("Arial", 10)).pack(anchor="w", padx=20, pady=(20, 0))
        self.amount_entry = tk.Entry(self.card, font=("Arial", 14), width=15)
        self.amount_entry.pack(pady=5, padx=20, fill="x")

        # From Currency
        tk.Label(self.card, text="From", font=("Arial", 10)).pack(anchor="w", padx=20, pady=(10, 0))
        self.from_menu = ttk.Combobox(self.card, values=self.currency_list, font=("Arial", 12), state="readonly")
        self.from_menu.set("USD")
        self.from_menu.pack(pady=5, padx=20, fill="x")

        # --- SWAP BUTTON (NEW FEATURE) ---
        self.swap_btn = tk.Button(self.card, text="⇅ Swap", command=self.swap_currencies, relief="flat", bg="#ddd")
        self.swap_btn.pack(pady=5)

        # To Currency
        tk.Label(self.card, text="To", font=("Arial", 10)).pack(anchor="w", padx=20)
        self.to_menu = ttk.Combobox(self.card, values=self.currency_list, font=("Arial", 12), state="readonly")
        self.to_menu.set("JPY")
        self.to_menu.pack(pady=5, padx=20, fill="x")

        # Convert Button
        self.convert_btn = tk.Button(self.main_frame, text="Convert", font=("Arial", 14, "bold"), 
                                     fg="white", relief="flat", command=self.perform_conversion)
        self.convert_btn.pack(pady=20, ipadx=40, ipady=5)

        # --- RESULTS SECTION ---
        self.result_label = tk.Label(self.main_frame, text="---", font=("Helvetica", 22, "bold"))
        self.result_label.pack(pady=(0, 5))

        # Inverse Rate Display (e.g. 1 JPY = 0.007 USD)
        self.rate_info_label = tk.Label(self.main_frame, text="", font=("Arial", 10))
        self.rate_info_label.pack()

        # Timestamp
        self.time_label = tk.Label(self.main_frame, text="Ready to convert", font=("Arial", 8))
        self.time_label.pack(pady=20, side="bottom")

    # --- LOGIC METHODS ---

    def swap_currencies(self):
        """Swaps the From and To selected values"""
        current_from = self.from_menu.get()
        current_to = self.to_menu.get()
        
        self.from_menu.set(current_to)
        self.to_menu.set(current_from)
        
        # Optional: Trigger conversion immediately after swap
        self.perform_conversion()

    def toggle_theme(self):
        """Switches between dark and light mode"""
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()

    def apply_theme(self):
        """Updates colors of all widgets based on current mode"""
        mode = "dark" if self.is_dark_mode else "light"
        c = self.colors[mode]

        # Update Main Window
        self.main_frame.config(bg=c["bg"])
        self.header_label.config(bg=c["bg"], fg=c["fg"])
        self.result_label.config(bg=c["bg"], fg=c["btn"]) # Result matches button color
        self.rate_info_label.config(bg=c["bg"], fg=c["text_sec"])
        self.time_label.config(bg=c["bg"], fg=c["text_sec"])
        
        # Update Card
        self.card.config(bg=c["card"])
        # Loop through children of card to update labels
        for widget in self.card.winfo_children():
            if isinstance(widget, tk.Label):
                widget.config(bg=c["card"], fg=c["fg"])
            elif isinstance(widget, tk.Button): # Swap button
                widget.config(bg=c["bg"], fg=c["fg"])

        # Buttons
        self.convert_btn.config(bg=c["btn"], activebackground=c["btn"])
        self.theme_btn.config(bg=c["bg"], fg=c["fg"], relief="flat")
        
        # Update Toggle Text
        self.theme_btn.config(text="☀️ Light Mode" if self.is_dark_mode else "🌙 Dark Mode")

    def perform_conversion(self):
        try:
            amount_str = self.amount_entry.get()
            if not amount_str: return
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid number.")
            return

        base = self.from_menu.get()
        target = self.to_menu.get()
        url = f"https://api.exchangerate-api.com/v4/latest/{base}"
        
        try:
            response = requests.get(url)
            data = response.json()
            rate = data['rates'][target]
            converted = amount * rate
            
            # Update Main Result
            self.result_label.config(text=f"{converted:,.2f} {target}")
            
            # Update Inverse Rate Logic
            # Avoid division by zero
            if rate > 0:
                inverse = 1 / rate
                self.rate_info_label.config(text=f"1 {base} = {rate} {target}  |  1 {target} = {inverse:.4f} {base}")
            
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            self.time_label.config(text=f"Last Updated: {now}")

        except Exception as e:
            messagebox.showerror("Error", f"Connection failed: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()