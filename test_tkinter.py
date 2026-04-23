"""
Minimal tkinter test to diagnose GUI issues
"""
import tkinter as tk

root = tk.Tk()
root.title("Test Window")
root.geometry("400x300")

label = tk.Label(root, text="If you see this, tkinter works!", font=("Arial", 16))
label.pack(pady=50)

button = tk.Button(root, text="Close", command=root.quit)
button.pack(pady=20)

print("Tkinter window created. Window should appear on screen.")
root.mainloop()
print("Tkinter window closed.")
