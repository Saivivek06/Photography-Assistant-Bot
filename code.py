import tkinter as tk
from tkinter import filedialog, Frame, Text, Scrollbar, Label, Entry, Button, messagebox, Toplevel
from PIL import Image, ImageTk, ImageStat, ImageEnhance
import numpy as np
import time
import cv2
import matplotlib.pyplot as plt
import requests

# Predefined User Authentication Data
users = {
    "vivek": "vivek123",
    "victor": "victor123",
    "emma": "pass123"
}

# Function to create a typing effect for messages
def type_text(widget, text, delay=15):
    widget.config(state="normal")
    widget.delete("1.0", tk.END)
    for char in text:
        widget.insert(tk.END, char)
        widget.update()
        time.sleep(delay / 1000.0)
    widget.insert(tk.END, "\n\n")
    widget.config(state="disabled")
    widget.yview(tk.END)

# Function to clear text display
def clear_text():
    chat_display.config(state="normal")
    chat_display.delete("1.0", tk.END)
    chat_display.config(state="disabled")

# Function to analyze image brightness and contrast
def analyze_image(file_path):

     img = Image.open(file_path)
    stat = ImageStat.Stat(img)
    brightness = stat.rms[0]

    img_cv = cv2.imread(file_path)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    contrast = gray.std()

    suggestions = []

    if brightness < 50:
        suggestions.append("🔅 **Image is too dark. Increase ISO by 200-400 or use better lighting.**")
    elif brightness > 200:
        suggestions.append("☀️ **Image is overexposed. Lower ISO by 100-300 or increase shutter speed slightly.**")

    if contrast < 40:
        suggestions.append("🎨 **Image lacks contrast. Increase contrast by 20-30% using editing tools or decrease shutter speed slightly.**")
    elif contrast > 80:
        suggestions.append("🌟 **Image has very high contrast. Reduce contrast by 15-25% or increase shutter speed slightly.**")

    return "\n".join(suggestions) if suggestions else "✅ **Excellent photo! No changes needed.**"

# Function to show RGB histogram
def show_histogram(file_path):
    img = cv2.imread(file_path)
    color = ('b', 'g', 'r')  # OpenCV uses BGR format

    plt.figure()
    for i, col in enumerate(color):
        hist = cv2.calcHist([img], [i], None, [256], [0, 256])
        plt.plot(hist, color=col)
        plt.xlim([0, 256])
    plt.title('RGB Histogram')
    plt.xlabel('Pixel Value')
    plt.ylabel('Frequency')
    plt.show()

# Function to handle image upload
def upload_from_gallery():
    global current_file_path, image  # Declare image as global
    file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.png;*.jpeg")])
    if file_path:
        img = Image.open(file_path)
        img = img.resize((320, 220), Image.Resampling.LANCZOS)
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img

        settings = analyze_image(file_path)
        chat_display.config(font=("Georgia", 20 , "bold"))  # Changed font style to Georgia
        type_text(chat_display, f"📸 **Image uploaded successfully!**\n{settings}")

        # Store the file path for later use
        current_file_path = file_path
        image = img  # Store the original image for enhancement

# Function to preview the enhanced image
preview_window = None  # Global variable to keep track of the preview window
def preview_enhanced_image(enhanced_img):
    global preview_window
    if preview_window is not None:
        preview_window.destroy()  # Close the existing preview window if it exists

    preview_window = Toplevel(root)
    preview_window.title("Preview Enhanced Image")

    # Convert the enhanced image to PhotoImage for display
    enhanced_img = enhanced_img.resize((320, 220), Image.Resampling.LANCZOS)
    img_preview = ImageTk.PhotoImage(enhanced_img)

    img_label = Label(preview_window, image=img_preview)
    img_label.image = img_preview  # Keep a reference to avoid garbage collection
    img_label.pack()

    # Ask user whether to save the enhanced image
    def ask_to_save():
        if messagebox.askyesno("Save Enhanced Image", "Would you like to save the enhanced image?"):
            save_enhanced_image(enhanced_img)

    Button(preview_window, text="Save Image", command=ask_to_save).pack(pady=10)

# Function to save the enhanced image
def save_enhanced_image(enhanced_img):
    file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")])
    if file_path:
        enhanced_img.save(file_path)
        messagebox.showinfo("Success", "Enhanced image saved successfully!")

# Function to enhance the uploaded image
def enhance_image():
    global current_file_path
    if current_file_path:
        img = Image.open(current_file_path)

        # Analyze the image for suggestions
        suggestions = analyze_image(current_file_path)

        # Apply enhancements based on suggestions
        if "too dark" in suggestions:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.5)  # Increase brightness

        if "overexposed" in suggestions:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(0.7)  # Decrease brightness

        if "lacks contrast" in suggestions:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.3)  # Increase contrast

        if "very high contrast" in suggestions:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(0.8)  # Decrease contrast

        # Show the preview of the enhanced image
        preview_enhanced_image(img)  # Pass the newly enhanced image

        type_text(chat_display, "✨ **Image enhanced successfully! Previewing now...**")

# Function to save recommendations to a text file
def save_recommendations():
    recommendations = chat_display.get("1.0", tk.END)
    if recommendations.strip():
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'w') as file:
                file.write(recommendations)
            messagebox.showinfo("Success", "Recommendations saved successfully!")
    else:
        messagebox.showwarning("Warning", "No recommendations to save.")

# Function to fetch weather data
def fetch_weather_data():
    # Replace 'YOUR_API_KEY' with your actual OpenWeatherMap API key
    api_key = "YOUR_API_KEY"
    location = "London"  # You can modify this to get the user's location dynamically
    url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        weather = data['weather'][0]['main'].lower()
        return weather
    else:
        return "clear"  # Default to clear if API call fails

# Functions for different photography options
def display_lighting():
    clear_text()
    weather = fetch_weather_data()
    tips = "💡 **Lighting Tips:**\n• Use natural light for soft shadows.\n• Golden hour (sunrise/sunset) provides warm tones.\n• Avoid harsh midday light; use reflectors or diffusers."

    if weather == "clear":
        tips += "\n\n**Advanced Tip:** Use ISO 100 and a shutter speed of 1/125s for optimal exposure."
    elif weather == "clouds":
        tips += "\n\n**Advanced Tip:** Use ISO 200 and a shutter speed of 1/60s to capture more light."
    elif weather == "rain":
        tips += "\n\n**Advanced Tip:** Use ISO 400 and a shutter speed of 1/30s to compensate for low light."

    type_text(chat_display, tips)

def display_iso():
    clear_text()
    weather = fetch_weather_data()
    tips = "📸 **ISO Settings:**\n• Bright daylight: ISO 100-200\n• Indoor/Night: ISO 800-3200\n• Use a lower ISO for less noise, but higher ISO for low-light conditions."

    if weather == "clear":
        tips += "\n\n**Advanced Tip:** Use ISO 100 for bright conditions."
    elif weather == "clouds":
        tips += "\n\n**Advanced Tip:** Use ISO 200 for overcast days."
    elif weather == "rain":
        tips += "\n\n**Advanced Tip:** Use ISO 400 to capture more light in low visibility."

    type_text(chat_display, tips)

def display_shutter_speed():
    clear_text()
    weather = fetch_weather_data()
    tips = "⏳ **Shutter Speed Guide:**\n• 1/1000s for fast motion (sports, birds)\n• 1/250s for portraits\n• 1/30s for low light or creative blur."

    if weather == "clear":
        tips += "\n\n**Advanced Tip:** Use a shutter speed of 1/125s for general outdoor photography."
    elif weather == "clouds":
        tips += "\n\n**Advanced Tip:** Use a shutter speed of 1/60s to allow more light."
    elif weather == "rain":
        tips += "\n\n**Advanced Tip:** Use a shutter speed of 1/30s to avoid motion blur in low light."

    type_text(chat_display, tips)

def display_aperture():
    clear_text()
    weather = fetch_weather_data()
    tips = "📷 **Aperture (f-stop) Guide:**\n• f/1.4 - f/2.8 for blurred backgrounds (portraits)\n• f/4 - f/8 for balanced sharpness (landscapes)\n• f/11+ for deep focus (architecture)."

    if weather == "clear":
        tips += "\n\n**Advanced Tip:** Use f/8 for landscapes to ensure depth of field."
    elif weather == "clouds":
        tips += "\n\n**Advanced Tip:** Use f/4 to allow more light in."
    elif weather == "rain":
        tips += "\n\n**Advanced Tip:** Use f/2.8 to maximize light capture."

    type_text(chat_display, tips)

def display_composition():
    clear_text()
    type_text(chat_display, "🎭 **Composition Tips:**\n• Use the rule of thirds for balanced framing.\n• Leading lines direct the viewer’s eye.\n• Experiment with perspectives for unique shots.")

# Function to close the application
def close_app():
    root.destroy()

# Function to minimize the application
def minimize_app():
    root.iconify()

# Function to handle user login
def login():
    username = username_entry.get()
    password = password_entry.get()

    if username in users and users[username] == password:
        root.attributes('-fullscreen', True)  # Enable fullscreen mode after login
        login_frame.pack_forget()
        create_main_interface(username)
    else:
        error_label.config(text="❌ Invalid credentials. Try again.", fg="red")

# Function to create the main interface
def create_main_interface(username):
    global chat_display, image_label

    # Create a close and minimize button at the top-right corner
    top_frame = Frame(root, bg="#1A2B3A")
    top_frame.pack(fill="x", side="top")

    Button(top_frame, text="➖", command=minimize_app, bg="#FFCC00", fg="black", font=("Arial", 14, "bold"), width=3).pack(side="right", padx=2, pady=2)
    Button(top_frame, text="❌", command=close_app, bg="red", fg="white", font=("Arial", 14, "bold"), width=3).pack(side="right", padx=2, pady=2)

    greeting_msg = f"👋 Hi {username}, welcome back!\nSelect an option below to get started."

    Label(root, text="📷 Photography Guide", font=("Comic Sans MS", 18, "bold"), fg="#005f99", bg="#1A2B3A").pack(pady=10)

    frame = Frame(root, bg="#1A2B3A", bd=2, relief="ridge")
    frame.pack(pady=10, fill="both", expand=True)

    # Change the font style here to Georgia
    chat_display = Text(frame, bg="#1A2B3A", fg="white", wrap="word", height=6, padx=10, pady=10, state="disabled", font=("Georgia", 18))
    chat_display.pack(side="left", fill="both", expand=True)

    scrollbar = Scrollbar(frame, command=chat_display.yview)
    scrollbar.pack(side="right", fill="y")
    chat_display.config(yscrollcommand=scrollbar.set)

    image_label = Label(root, bg="#1A2B3A")
    image_label.pack(pady=15)

    button_frame = Frame(root, bg="#1A2B3A")
    button_frame.pack(pady=10)

    # Change the button layout to 4x2
    buttons = [
        ("💡 Lighting", display_lighting, "#66A3D2"),
        ("📸 ISO ", display_iso, "#5582B3"),
        ("⏳ Shutter Speed", display_shutter_speed, "#41729F"),
        ("📷 Aperture", display_aperture, "#30608D"),
        ("🎭 Composition", display_composition, "#204E75"),
        ("🖼 Upload Image", upload_from_gallery, "#0E3D5D"),
        ("✨ Enhance Image", enhance_image, "#0E3D5D"),
        ("📊 Histogram", lambda: show_histogram(current_file_path), "#0E3D5D"),
    ]

    # Adjust the grid layout for 4 columns and 2 rows
    for i, (text, command, color) in enumerate(buttons):
        btn = Button(button_frame, text=text, command=command, font=("Arial", 12, "bold"),
                     bg=color, fg="white", width=22, height=2, bd=1, relief="ridge",
                     activebackground="#2B486B", cursor="hand2")
        btn.grid(row=i // 4, column=i % 4, padx=20, pady=20)  # Change to 4 columns

        # Bind hover events
        btn.bind("<Enter>", lambda e: e.widget.config(bg='yellow', fg='black'))  # Change to yellow background and black text
        btn.bind("<Leave>", lambda e: e.widget.config(bg=color, fg='white'))  # Revert to original color

    type_text(chat_display, greeting_msg)

# Initialize main window
root = tk.Tk()
root.title("📷 Photography Assistant")
root.geometry("500x400")
root.configure(bg="#1A2B3A")

login_frame = Frame(root, bg="#1A2B3A")
login_frame.pack(pady=60)

Label(login_frame, text="🔑 User Login", font=("Arial", 16, "bold"), fg="white", bg="#1A2B3A").pack(pady=5)
Label(login_frame, text="📛 Username:", font=("Arial", 14, "bold"), fg="white", bg="#1A2B3A").pack()
username_entry = Entry(login_frame, width=30)
username_entry.pack(pady=5)

Label(login_frame, text="🔑 Password:", font=("Arial", 14, "bold"), fg="white", bg="#1A2B3A").pack()
password_entry = Entry(login_frame, width=30, show="*")
password_entry.pack(pady=5)

error_label = Label(login_frame, text="", bg="#1A2B3A")
error_label.pack()

Button(login_frame, text="Login", command=login, bg="#005f99", fg="white", width=20, height=2, font=("Arial", 14, "bold")).pack(pady=10)

root.mainloop()
