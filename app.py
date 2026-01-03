import tkinter as tk
from tkinter import filedialog, messagebox
import camelot
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
import os
import cv2
import numpy as np

def is_text_pdf(path):
    try:
        tables = camelot.read_pdf(path, pages="1")
        return len(tables) > 0
    except:
        return False

def browse_pdf():
    file = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
    pdf_path.set(file)

def convert_pdf():
    if not pdf_path.get():
        messagebox.showerror("Error", "Please select a PDF")
        return

    os.makedirs("output", exist_ok=True)

    try:
        if is_text_pdf(pdf_path.get()):
            tables = camelot.read_pdf(
                pdf_path.get(),
                pages="all",
                flavor="stream"
            )

            for i, table in enumerate(tables):
                table.df.to_csv(
                    f"output/table_{i+1}.csv",
                    index=False
                )

            messagebox.showinfo(
                "Success",
                f"Text PDF detected.\n{len(tables)} CSV files created."
            )

        else:
            images = convert_from_path(pdf_path.get(), dpi=300)
            all_rows = []

            for img in images:
                img_np = np.array(img)
                gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
                thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

                text = pytesseract.image_to_string(
                    thresh,
                    config="--psm 6"
                )

                for line in text.split("\n"):
                    if line.strip():
                        all_rows.append(line.split())

            df = pd.DataFrame(all_rows)
            df.to_csv("output/ocr_output.csv", index=False)

            messagebox.showinfo(
                "Success",
                "Scanned PDF detected.\nOCR CSV created."
            )

    except Exception as e:
        messagebox.showerror("Error", str(e))

# UI
root = tk.Tk()
root.title("PDF to CSV Converter")
root.geometry("460x240")

pdf_path = tk.StringVar()

tk.Label(
    root,
    text="PDF to CSV Converter",
    font=("Arial", 12, "bold")
).pack(pady=10)

tk.Entry(root, textvariable=pdf_path, width=55).pack(pady=5)
tk.Button(root, text="Browse PDF", command=browse_pdf).pack(pady=5)
tk.Button(
    root,
    text="Convert to CSV",
    command=convert_pdf,
    bg="green",
    fg="white"
).pack(pady=15)

root.mainloop()
