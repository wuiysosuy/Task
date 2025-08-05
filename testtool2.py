import os
import easyocr
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

class ImageToWordConverter:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Chuyển đổi Hình ảnh sang Word (EasyOCR)")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')

        self.language_map = {
            "Tiếng Việt": "vi",
            "Tiếng Anh": "en",
            "Tiếng Pháp": "fr",
            "Tiếng Đức": "de",
            "Tiếng Nhật": "ja",
            "Tiếng Trung": "ch_sim",
        }

        self.reader = None
        self.image_path = None
        self.extracted_data = []

        self.setup_ui()

    def setup_ui(self):
        title_label = tk.Label(self.root, text="📄 Chuyển đổi Hình ảnh sang Word (EasyOCR)",
                               font=('Arial', 20, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(fill='x', pady=(0, 20))

        select_btn = tk.Button(self.root, text="📁 Chọn hình ảnh", command=self.select_image,
                               font=('Arial', 12), bg='#3498db', fg='white', relief='flat')
        select_btn.pack(pady=10)

        self.file_label = tk.Label(self.root, text="Chưa chọn file nào", font=('Arial', 10),
                                   bg='#f0f0f0', fg='#7f8c8d')
        self.file_label.pack()

        self.lang_var = tk.StringVar(value="Tiếng Việt")
        lang_combo = ttk.Combobox(self.root, textvariable=self.lang_var,
                                  values=list(self.language_map.keys()), state="readonly")
        lang_combo.pack(pady=10)

        self.process_btn = tk.Button(self.root, text="🔄 Chuyển đổi", command=self.start_conversion,
                                     font=('Arial', 12), bg='#27ae60', fg='white', relief='flat', state='disabled')
        self.process_btn.pack(pady=10)

        self.save_btn = tk.Button(self.root, text="💾 Lưu file Word", command=self.save_word,
                                  font=('Arial', 12), bg='#e74c3c', fg='white', relief='flat', state='disabled')
        self.save_btn.pack(pady=10)

    def select_image(self):
        file_types = [('Image Files', '*.png *.jpg *.jpeg *.bmp *.tiff')]
        filename = filedialog.askopenfilename(title="Chọn hình ảnh", filetypes=file_types)
        if filename:
            self.image_path = filename
            self.file_label.config(text=os.path.basename(filename), fg='#27ae60')
            self.process_btn.config(state='normal')

    def start_conversion(self):
        thread = threading.Thread(target=self.convert_image)
        thread.daemon = True
        thread.start()

    def convert_image(self):
        if not self.reader:
            lang_code = self.language_map[self.lang_var.get()]
            self.reader = easyocr.Reader([lang_code], gpu=False)

        self.extracted_data = self.reader.readtext(self.image_path)
        messagebox.showinfo("Hoàn tất", f"Đã nhận diện {len(self.extracted_data)} vùng văn bản!")
        self.save_btn.config(state='normal')

    def save_word(self):
        if not self.extracted_data:
            messagebox.showerror("Lỗi", "Không có dữ liệu để lưu!")
            return

        filename = filedialog.asksaveasfilename(defaultextension=".docx",
                                                filetypes=[("Word files", "*.docx")],
                                                title="Lưu file Word")
        if not filename:
            return

        # Lấy kích thước ảnh
        img = Image.open(self.image_path)
        img_width, img_height = img.size
        dpi = 96  # giả định 96 DPI
        width_inch = img_width / dpi
        height_inch = img_height / dpi

        doc = Document()
        section = doc.sections[0]
        section.page_width = Inches(width_inch)
        section.page_height = Inches(height_inch)

        for box, text, conf in self.extracted_data:
            (x1, y1), (x2, y2), (x3, y3), (x4, y4) = box
            x = min(x1, x2, x3, x4) / dpi
            y = min(y1, y2, y3, y4) / dpi
            w = max(x1, x2, x3, x4) - min(x1, x2, x3, x4)
            h = max(y1, y2, y3, y4) - min(y1, y2, y3, y4)

            textbox = self.add_textbox(doc, text, x, y, w/dpi, h/dpi)
            # text box giữ nguyên vị trí

        doc.save(filename)
        messagebox.showinfo("Thành công", f"Đã lưu file Word: {os.path.basename(filename)}")

    def add_textbox(self, doc, text, left_inch, top_inch, width_inch, height_inch):
        shape = doc.sections[0].header.add_shape(1, Inches(width_inch), Inches(height_inch))
        # Đây là placeholder, python-docx không hỗ trợ TextBox trực tiếp → cần XML chỉnh tay.
        # Có thể nâng cấp: xuất ra docx template và thêm textbox bằng lxml.

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ImageToWordConverter()
    app.run()
