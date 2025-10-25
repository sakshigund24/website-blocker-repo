import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog, scrolledtext
import webbrowser
import random, string, smtplib, os
from email.mime.text import MIMEText
from email.header import Header# 📧 Email Config
SENDER_EMAIL = "sakshigund2406@gmail.com"
SENDER_PASSWORD = "djlz gvjs gsjv blda"  # Replace with Gmail App Password


# -------------------- Utility Functions --------------------
def generate_password(length=6):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


def clean_text(text):
    return text.replace('\xa0', ' ')

def send_email(recipient, password):
    """Send email with blocking password (UTF-8 safe)"""
    try:
        body = clean_text(f"Your website blocking password is: {password}")

        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = Header(clean_text("Your Website Blocker Password"), "utf-8")
        msg["From"] = SENDER_EMAIL
        msg["To"] = clean_text(recipient)

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        print("Email sent successfully!")
        return True
    except Exception as e:
        print("Email error:", e)
        return False




def is_malicious(url):
    """Check for suspicious keywords in URL"""
    suspicious_keywords = ["phish", "malware", "scam", "hack", "attack"]
    return any(word in url.lower() for word in suspicious_keywords)


def block_website(url):
    """Block website by adding it to hosts file"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts" if os.name == "nt" else "/etc/hosts"
    redirect = "127.0.0.1"
    domains = [url.replace("www.", ""), "www." + url.replace("www.", "")]

    try:
        with open(hosts_path, "r+") as file:
            content = file.read()
            for domain in domains:
                if domain not in content:
                    file.write(f"{redirect} {domain}\n")
        return True
    except PermissionError:
        messagebox.showerror("Permission Denied",
                             "⚠ You must run this program as Administrator to block websites.\n\n"
                             "Right-click on your terminal/VS Code and choose 'Run as administrator'.")
        return False


def unblock_website(url):
    """Unblock website by removing from hosts file"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts" if os.name == "nt" else "/etc/hosts"
    domains = [url.replace("www.", ""), "www." + url.replace("www.", "")]
    try:
        with open(hosts_path, "r+") as file:
            lines = file.readlines()
            file.seek(0)
            for line in lines:
                if not any(domain in line for domain in domains):
                    file.write(line)
            file.truncate()
        return True
    except PermissionError:
        messagebox.showerror("Permission Denied",
                             "⚠ You must run this program as Administrator to unblock websites.\n\n"
                             "Right-click on your terminal/VS Code and choose 'Run as administrator'.")
        return False


def show_popup(root, msg, color="green"):
    """Small popup notification"""
    popup = tk.Toplevel(root)
    popup.overrideredirect(True)
    popup.geometry("250x60+800+600")
    popup.configure(bg=color)

    tk.Label(popup, text=msg, font=("Arial", 10, "bold"), bg=color, fg="white").pack(expand=True, fill="both")

    popup.after(20000, popup.destroy)  # auto close after 2s


# -------------------- Main App Class --------------------
class App:
    def open_project_info(self):
        html_path = os.path.abspath(r"D:\supraja submisions\adv-malicious-website-blocker-repo\project_info.html")
        if os.path.exists(html_path):
            webbrowser.open(f"file://{html_path}")
        else:
            messagebox.showerror("Error", "project_info.html not found.")

    def __init__(self, root, user_email):
        self.root = root
        self.root.title(f"Advanced Website Blocker - {user_email}")
        self.root.geometry("720x620")
        self.root.configure(bg="#e6f2ff")
        self.root.resizable(False, False)
        self.user_email = user_email


        # Header
        tk.Label(root, text="🚫 Advanced Malicious Website Blocker", font=("Arial", 18, "bold"),
                 bg="#004080", fg="white", pady=10).pack(fill="x")

        # Input frame
        input_frame = tk.Frame(root, bg="#ffffff", bd=2, relief="groove")
        input_frame.pack(pady=15, padx=20, fill="x")
        input_frame.grid_columnconfigure(1, weight=1)

        tk.Label(input_frame, text="Enter Website URL:", font=("Arial", 11, "bold"), bg="#ffffff").grid(
            row=0, column=0, padx=10, pady=8, sticky="e")
        self.url_entry = tk.Entry(input_frame, font=("Arial", 11))
        self.url_entry.grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        tk.Label(input_frame, text="Or paste multiple URLs:", font=("Arial", 11, "bold"), bg="#ffffff").grid(
            row=1, column=0, padx=10, pady=8, sticky="ne")
        self.multi_url_text = tk.Text(input_frame, height=5, font=("Arial", 10))
        self.multi_url_text.grid(row=1, column=1, padx=10, pady=8, sticky="ew")

        # Buttons
        button_frame = tk.Frame(root, bg="#e6f2ff")
        button_frame.pack(pady=10)

        self.create_button(button_frame, "Check Website", self.check_website)
        self.create_button(button_frame, "Check Multiple URLs", self.check_multiple_websites)
        self.create_button(button_frame, "Upload URL File (.txt)", self.upload_url_file)
        self.create_button(button_frame, "Unblock Website", self.unblock_popup)
        self.create_button(button_frame, "Logout", self.logout)
        self.create_button(button_frame, "View Project Info", self.open_project_info)

        # Status Label
        self.status_label = tk.Label(root, text="", font=("Arial", 12, "bold"), bg="#e6f2ff")
        self.status_label.pack(pady=10)

    # -------------------- UI Helpers --------------------
    def create_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, font=("Arial", 10, "bold"), bg="#0066cc", fg="white",
                        activebackground="#004c99", width=25, command=command)
        btn.pack(pady=5)

    # -------------------- Check Single Website --------------------
    def check_website(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a website URL.")
            return
        if not url.startswith("www."):
            url = "www." + url

        if is_malicious(url):
            self.status_label.config(text=f"⚠ {url} appears MALICIOUS!", fg="#cc0000")

            # Ask user if they want to block the site
            block_confirm = messagebox.askyesno("Confirm Block", f"The website {url} appears malicious.\nDo you want to block it?")
            if not block_confirm:
                self.status_label.config(text=f"{url} was not blocked.", fg="#0066cc")
                return

            # Generate password and send email
            password = generate_password()
            if send_email(self.user_email, password):
                messagebox.showinfo("Email Sent", f"A blocking password was sent to {self.user_email}")
            else:
                messagebox.showerror("Error", "Failed to send email. Check SMTP settings.")
                return

            entered_pass = simpledialog.askstring("Password", "Enter the password sent to your email:", show="*")
            if entered_pass == password:
                if block_website(url):
                    show_popup(self.root, f"{url} Blocked!", "red")
            else:
                messagebox.showerror("Error", "Incorrect password! Access denied.")
        else:
            self.status_label.config(text=f"{url} is safe to visit.", fg="#009933")


    # -------------------- Unblock Popup --------------------
    def unblock_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Unblock Website")
        win.geometry("350x150")

        tk.Label(win, text="Enter website to unblock:", font=("Arial", 11)).pack(pady=10)
        entry = tk.Entry(win, width=40)
        entry.pack(pady=5)

        def do_unblock():
            url = entry.get().strip()
            if url:
                if unblock_website(url):
                    show_popup(self.root, f"{url} Unblocked!", "blue")
                win.destroy()

        tk.Button(win, text="Unblock", command=do_unblock, bg="blue", fg="white").pack(pady=10)

    # -------------------- Multiple URLs --------------------
    def check_multiple_websites(self):
        raw_input = self.multi_url_text.get("1.0", tk.END)
        urls = []
        for line in raw_input.splitlines():
            urls.extend([url.strip() for url in line.split(",") if url.strip()])
        if not urls:
            messagebox.showwarning("Warning", "No URLs found.")
            return
        self.process_urls(urls)

    def upload_url_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if filepath:
            try:
                with open(filepath, 'r') as f:
                    urls = [line.strip() for line in f if line.strip()]
                self.process_urls(urls)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to read file: {e}")

    def process_urls(self, urls):
        results = {}
        for url in urls:
            if not url.startswith("www."):
                url = "www." + url
            if is_malicious(url):
                results[url] = "⚠ MALICIOUS"
                block_website(url)
            else:
                results[url] = " SAFE"
        self.display_results(results)

    def display_results(self, results):
        result_win = tk.Toplevel(self.root)
        result_win.title("Scan Results")
        result_win.geometry("600x400")
        result_win.configure(bg="#ffffff")

        result_text = scrolledtext.ScrolledText(result_win, wrap="word", font=("Arial", 11), bg="#f9f9f9")
        result_text.pack(expand=True, fill="both", padx=10, pady=10)

        for i, (url, status) in enumerate(results.items()):
            tag = f"row{i}"
            color = "#cc0000" if "MALICIOUS" in status else "#00cc22"
            bg_color = "#f2f2f2" if i % 2 == 0 else "#ffffff"
            result_text.insert("end", f"{url} → {status}\n", tag)
            result_text.tag_config(tag, foreground=color, background=bg_color)

    # -------------------- Logout --------------------
    def logout(self):
        self.root.destroy()
        from main import LoginWindow
        new_root = tk.Tk()
        LoginWindow(new_root)
        new_root.mainloop()