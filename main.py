import tkinter as tk
from tkinter import messagebox
from user_auth import create_user_table, register_user, authenticate_user
from blocker_app import App
import re


# ---------------- Email & Password Validation ---------------- #
def is_valid_email(email):
    """Validate email format."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


def is_strong_password(password):
    """Check if password is strong enough."""
    if len(password) < 8:
        return False
    if password.isalpha() or password.isnumeric():
        return False
    return True


# ---------------- Login Window ---------------- #
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login - Advanced Malicious Website Blocker")
        self.root.geometry("400x320")
        self.root.resizable(False, False)

        # Title
        tk.Label(root, text="🔒 Advanced Malicious Website Blocker",
                 font=("Arial", 14, "bold")).pack(pady=15)

        # Login Frame
        frame = tk.Frame(root)
        frame.pack(pady=10)

        tk.Label(frame, text="Email:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.email_entry = tk.Entry(frame, width=35)
        self.email_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Password:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.password_entry = tk.Entry(frame, width=35, show="*")
        self.password_entry.grid(row=1, column=1, pady=5)

        tk.Button(root, text="Login", width=15, command=self.login).pack(pady=5)
        tk.Button(root, text="Create Account", width=15, command=self.signup_window).pack(pady=5)
        tk.Button(root, text="Exit", width=15, command=root.quit).pack(pady=5)

    # ---------------- Login function ---------------- #
    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if not email or not password:
            messagebox.showwarning("Warning", "Please enter both email and password.")
            return

        if authenticate_user(email, password):
            messagebox.showinfo("Welcome", f"Login successful! Logged in as {email}")
            self.root.destroy()  # Close login window
            self.open_blocker_app(email)
        else:
            messagebox.showerror("Error", "Invalid credentials! Try again.")

    # ---------------- Signup popup ---------------- #
    def signup_window(self):
        signup_win = tk.Toplevel(self.root)
        signup_win.title("Create Account")
        signup_win.geometry("400x380")
        signup_win.resizable(False, False)

        tk.Label(signup_win, text="Create Your Account", font=("Arial", 13, "bold")).pack(pady=15)
        frame = tk.Frame(signup_win)
        frame.pack(pady=10)

        tk.Label(frame, text="Name:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        name_entry = tk.Entry(frame, width=35)
        name_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Email:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        email_entry = tk.Entry(frame, width=35)
        email_entry.grid(row=1, column=1, pady=5)

        tk.Label(frame, text="Password:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        pass_entry = tk.Entry(frame, width=35, show="*")
        pass_entry.grid(row=2, column=1, pady=5)

        tk.Label(frame, text="Confirm Password:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        conf_entry = tk.Entry(frame, width=35, show="*")
        conf_entry.grid(row=3, column=1, pady=5)

        # Signup button
        def create_acc():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            pw = pass_entry.get().strip()
            cpw = conf_entry.get().strip()

            if not all([name, email, pw, cpw]):
                messagebox.showwarning("Warning", "Please fill all fields!")
                return

            if not is_valid_email(email):
                messagebox.showerror("Error", "Invalid email format!")
                return

            if not is_strong_password(pw):
                messagebox.showerror("Error", "Password must be at least 8 characters long and include both letters and numbers.")
                return

            if pw != cpw:
                messagebox.showerror("Error", "Passwords do not match!")
                return

            ok, msg = register_user(name, email, pw)
            if ok:
                messagebox.showinfo("Success", msg)
                signup_win.destroy()
            else:
                messagebox.showerror("Error", msg)

        tk.Button(signup_win, text="Sign Up", width=15, command=create_acc).pack(pady=15)

    # ---------------- Open main app ---------------- #
    def open_blocker_app(self, email):
        new_root = tk.Tk()
        App(new_root, user_email=email)
        new_root.mainloop()


# ---------------- Run Program ---------------- #
if __name__ == "__main__":
    create_user_table()  # Ensure user table exists
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()
