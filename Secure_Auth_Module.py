import hashlib
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk  
import pyotp                    
import qrcode                   
import io
import os

# --- 1. DESIGN CONFIGURATION (Professional Blue Theme) ---

BG_COLOR = "#1F2933"       
CARD_COLOR = "#FFFFFF"     
INPUT_BG = "#F0F4F8"       
TEXT_COLOR = "#1F2933"     
BTN_REG_COLOR = "#218F9E"  
BTN_LOG_COLOR = "#186191"  
LABEL_COLOR = "#616E7C"    

# Fonts (Sleek Style)
FONT_TITLE = ("Trebuchet MS", 26, "bold")
FONT_LABEL = ("Trebuchet MS", 10, "bold")
FONT_INPUT = ("Trebuchet MS", 12)
FONT_BTN = ("Trebuchet MS", 11, "bold")

# --- 2. AUTHENTICATION LOGIC ---

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def save_user_with_secret(username, hashed_password, secret_key):
    try:
        with open("users.txt", "a") as file:
            file.write(f"{username} {hashed_password} {secret_key}\n")
        return True
    except Exception as e:
        print(f"Error saving user: {e}")
        return False

def get_user_data(username):
    if not os.path.exists("users.txt"):
        return None
    with open("users.txt", "r") as file:
        for line in file:
            parts = line.strip().split()
            if len(parts) >= 2:
                stored_user, stored_hash = parts[0], parts[1]
                stored_secret = parts[2] if len(parts) > 2 else None
                if stored_user == username:
                    return (stored_hash, stored_secret)
    return None

# --- 3. UI HELPER FUNCTIONS ---
def create_stylish_input(parent, label_text, is_password=False):
    # Label
    tk.Label(parent, text=label_text, bg=CARD_COLOR, fg=LABEL_COLOR, font=FONT_LABEL).pack(anchor="w", pady=(15, 5))
    
    # Input Frame (To give the flat, rounded look)
    input_frame = tk.Frame(parent, bg=INPUT_BG, bd=0)
    input_frame.pack(fill="x", ipady=4)
    
    # Entry Field
    entry = tk.Entry(input_frame, 
                     font=FONT_INPUT, 
                     bg=INPUT_BG, 
                     fg=TEXT_COLOR, 
                     relief="flat",
                     highlightthickness=1, 
                     highlightbackground=INPUT_BG,
                     show="●" if is_password else "")
    entry.pack(fill="x", padx=10, pady=6)
    return entry

# --- 4. MFA WINDOW (The Pop-up) ---
def open_mfa_window(username, secret_key, is_new_setup=False):
    mfa_win = tk.Toplevel(root)
    mfa_win.title("Security Check")
    mfa_win.geometry("420x650")
    mfa_win.configure(bg="#F5F7FA")

    tk.Label(mfa_win, text="multi-Factor Auth", font=("Trebuchet MS", 22, "bold"), bg="#F5F7FA", fg=TEXT_COLOR).pack(pady=40)

    if is_new_setup:
        tk.Label(mfa_win, text="Scan with Google Authenticator", font=("Trebuchet MS", 11), bg="#F5F7FA", fg=LABEL_COLOR).pack()
        
        # QR Generation
        auth_uri = pyotp.totp.TOTP(secret_key).provisioning_uri(name=username, issuer_name="SecureApp")
        qr = qrcode.make(auth_uri)
        img_buffer = io.BytesIO()
        qr.save(img_buffer)
        img_buffer.seek(0)
        pil_image = Image.open(img_buffer).resize((220, 220))
        tk_image = ImageTk.PhotoImage(pil_image)

        qr_lbl = tk.Label(mfa_win, image=tk_image, bg="white", bd=0)
        qr_lbl.image = tk_image
        qr_lbl.pack(pady=25)
        
        tk.Label(mfa_win, text=f"Secret Key: {secret_key}", font=("Consolas", 10), bg="#F5F7FA", fg=LABEL_COLOR).pack()
    else:
        tk.Label(mfa_win, text="Enter 6-digit Code", font=("Trebuchet MS", 12), bg="#F5F7FA", fg=LABEL_COLOR).pack(pady=60)

    # Code Input
    code_entry = tk.Entry(mfa_win, font=("Consolas", 28), justify='center', bg="white", relief="flat", bd=0, highlightthickness=1)
    code_entry.pack(pady=10, ipadx=10, ipady=5)

    def verify():
        totp = pyotp.TOTP(secret_key)
        if totp.verify(code_entry.get().strip()):
            messagebox.showinfo("Success", "Identity Verified!")
            mfa_win.destroy()
            root.destroy()
        else:
            messagebox.showerror("Error", "Invalid Code")

    tk.Button(mfa_win, text="VERIFY", command=verify, bg=BTN_LOG_COLOR, fg="white", font=FONT_BTN, relief="flat", bd=0, cursor="hand2").pack(pady=40, ipadx=40, ipady=10)

# --- 5. MAIN BUTTON ACTIONS ---
def register():
    user = user_entry.get().strip()
    pw = pass_entry.get().strip()
    if not user or not pw: return messagebox.showwarning("Warning", "Fields cannot be empty")
    
    if get_user_data(user): return messagebox.showerror("Error", "User exists")
    
    sec = pyotp.random_base32()
    if save_user_with_secret(user, hash_password(pw), sec):
        open_mfa_window(user, sec, True)

def login():
    user = user_entry.get().strip()
    pw = pass_entry.get().strip()
    data = get_user_data(user)
    if data and data[0] == hash_password(pw):
        open_mfa_window(user, data[1], False)
    else:
        messagebox.showerror("Failed", "Invalid Credentials")

# --- 6. GUI SETUP (Building the selected design) ---
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Secure Authentication System")
    root.geometry("500x720")
    root.configure(bg=BG_COLOR)

    # 1. The White Card
    card = tk.Frame(root, bg=CARD_COLOR, padx=45, pady=60)
    card.place(relx=0.5, rely=0.5, anchor="center", width=440)

    # 2. Header
    tk.Label(card, text="SECURE LOGIN", font=FONT_TITLE, bg=CARD_COLOR, fg=TEXT_COLOR).pack(pady=(0, 25))

    # 3. Inputs
    user_entry = create_stylish_input(card, "Username")
    pass_entry = create_stylish_input(card, "Password", True)

    # Spacer
    tk.Frame(card, height=35, bg=CARD_COLOR).pack()

    # 4. Buttons (Teal and Blue with no borders)
    btn_style = {"font": FONT_BTN, "fg": "white", "relief": "flat", "bd": 0, "cursor": "hand2"}

    tk.Button(card, text="REGISTER NEW ACCOUNT", command=register, 
              bg=BTN_REG_COLOR, **btn_style).pack(fill="x", ipady=12, pady=6)

    tk.Button(card, text="LOGIN", command=login, 
              bg=BTN_LOG_COLOR, **btn_style).pack(fill="x", ipady=12, pady=6)

    # 5. Footer
    tk.Label(root, text="Secure OS Project v1.0", bg=BG_COLOR, fg="#8696A6", font=("Trebuchet MS", 9)).pack(side="bottom", pady=25)

    root.mainloop()