import os
import sys
import cv2
import numpy as np  
from PIL import Image
import pytesseract
from docx import Document
from docx.shared import Inches
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['TESSDATA_PREFIX'] = r'C:\Program Files\Tesseract-OCR\tessdata'

#xử lý hình ảnh 
def sharpen_image(img):
    kernel = np.array([[0, -1, 0],
                       [-1, 5, -1],
                       [0, -1, 0]])
    return cv2.filter2D(img, -1, kernel)

def adaptive_threshold(img):
    return cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 11, 2)

def morphology_operations(img):
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2,2))
    return cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel)

def denoise_image(img):
    return cv2.fastNlMeansDenoising(img, h=10, templateWindowSize=7,
                                  searchWindowSize=21)

def adjust_gamma(img, gamma=1.5):
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255
                    for i in np.arange(0, 256)]).astype("uint8")
    return cv2.LUT(img, table)


def enhance_document(img):
    # Đọc ảnh
    img = cv2.imread(img, 0)  # 0 = grayscale
    
    img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

    # Tiền xử lý
    img = cv2.GaussianBlur(img, (3,3), 0)
    img = adjust_gamma(img, 1.2)
    img = denoise_image(img)
    
    # Xử lý chính
    img = sharpen_image(img)
    img = adaptive_threshold(img)
    img = morphology_operations(img)
    
    return img

class ImageToWordConverter:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Chuyển đổi Hình ảnh sang Word")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')

        self.language_map = {
            "Tiếng Việt": "vie",
            "Tiếng Anh": "eng",
            "Tiếng Pháp": "fra",
            "Tiếng Đức": "deu",
            "Tiếng Nhật": "jpn",
            "Tiếng Trung": "chi_sim",
        }
        
        # Biến lưu trữ
        self.image_path = None
        self.extracted_text = ""
        
        # Thiết lập giao diện
        self.setup_ui()
        
    def setup_ui(self):
        """Thiết lập giao diện người dùng"""
        # Tiêu đề
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame, 
            text="📄 Chuyển đổi Hình ảnh sang Word",
            font=('Arial', 24, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(expand=True)
        
        # Frame chính
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20)
        
        # Frame chọn file
        file_frame = tk.LabelFrame(
            main_frame, 
            text="1. Chọn hình ảnh", 
            font=('Arial', 12, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        file_frame.pack(fill='x', pady=10)
        
        # Nút chọn file
        select_btn = tk.Button(
            file_frame,
            text="📁 Chọn hình ảnh",
            command=self.select_image,
            font=('Arial', 12),
            bg='#3498db',
            fg='white',
            relief='flat',
            padx=20,
            pady=10
        )
        select_btn.pack(pady=10)
        
        # Label hiển thị file đã chọn
        self.file_label = tk.Label(
            file_frame,
            text="Chưa chọn file nào",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        self.file_label.pack(pady=(0, 10))
        
         # Frame chọn ngôn ngữ
        lang_frame = tk.LabelFrame(
            main_frame,
            text="2. Chọn ngôn ngữ",
            font=('Arial', 12, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        lang_frame.pack(fill='x', pady=10)

        # Combobox ngôn ngữ
        self.language_var = tk.StringVar(value="Tiếng Việt")
        language_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.language_var,
            values=list(self.language_map.keys()),
            state="readonly",
            font=('Arial', 11)
        )
        language_combo.pack(pady=10)
        
        # Frame xử lý
        process_frame = tk.LabelFrame(
            main_frame,
            text="3. Xử lý",
            font=('Arial', 12, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        process_frame.pack(fill='x', pady=10)
        
        # Nút xử lý
        self.process_btn = tk.Button(
            process_frame,
            text="🔄 Chuyển đổi",
            command=self.start_conversion,
            font=('Arial', 12),
            bg='#27ae60',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            state='disabled'
        )
        self.process_btn.pack(pady=10)
        
        # Thanh tiến trình
        self.progress = ttk.Progressbar(
            process_frame,
            mode='indeterminate',
            length=400
        )
        self.progress.pack(pady=10)
        
        # Label trạng thái
        self.status_label = tk.Label(
            process_frame,
            text="Sẵn sàng...",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        self.status_label.pack()
        
        # Frame kết quả
        result_frame = tk.LabelFrame(
            main_frame,
            text="4. Kết quả",
            font=('Arial', 12, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        result_frame.pack(fill='both', expand=True, pady=10)
        # Nút lưu Word
        self.save_btn = tk.Button(
            result_frame,
            text="💾 Lưu file Word",
            command=self.save_word_file,
            font=('Arial', 12),
            bg='#e74c3c',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            state='disabled'
        )
        self.save_btn.pack(pady=10)
        
        # Text area hiển thị kết quả
        text_frame = tk.Frame(result_frame, bg='#f0f0f0')
        text_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.result_text = tk.Text(
            text_frame,
            wrap='word',
            font=('Arial', 11),
            bg='white',
            relief='solid',
            borderwidth=1
        )
        
        scrollbar = tk.Scrollbar(text_frame, orient='vertical', command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        
        self.result_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        
        
    def select_image(self):
        """Chọn file hình ảnh"""
        file_types = [
            ('Tất cả hình ảnh', '*.png *.jpg *.jpeg *.gif *.bmp *.tiff'),
            ('PNG files', '*.png'),
            ('JPEG files', '*.jpg *.jpeg'),
            ('GIF files', '*.gif'),
            ('BMP files', '*.bmp'),
            ('TIFF files', '*.tiff')
        ]

        filename = filedialog.askopenfilename(
            title="Chọn hình ảnh",
            filetypes=file_types
        )

        if filename:
            self.image_path = filename
            
            self.file_label.config(
                text=f"📄 {os.path.basename(filename)}",
                fg='#27ae60'
            )
            self.process_btn.config(state='normal')

    def start_conversion(self):
        """Bắt đầu quá trình chuyển đổi"""
        if not self.image_path:
            messagebox.showerror("Lỗi", "Vui lòng chọn hình ảnh trước!")
            return

        thread = threading.Thread(target=self.convert_image_to_text)
        thread.daemon = True
        thread.start()

    def convert_image_to_text(self):
        """Chuyển đổi hình ảnh thành văn bản"""
        try:
            self.root.after(0, self.update_status, "Đang xử lý hình ảnh...")
            self.root.after(0, self.progress.start)
            self.root.after(0, lambda: self.process_btn.config(state='disabled'))

            image = Image.open(self.image_path)

            language = self.language_var.get()
            lang_code = self.language_map.get(language, "vie")

            self.root.after(0, self.update_status, "Đang nhận dạng văn bản...")

            text = pytesseract.image_to_string(image, lang=lang_code)

            self.extracted_text = text.strip()

            self.root.after(0, self.display_result)

        except Exception as e:
            self.root.after(0, self.show_error, str(e))
        finally:
            self.root.after(0, self.progress.stop)
            self.root.after(0, lambda: self.process_btn.config(state='normal'))

    def display_result(self):
        """Hiển thị kết quả"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, self.extracted_text)

        if self.extracted_text:
            self.update_status(f"Đã nhận dạng {len(self.extracted_text)} ký tự")
            self.save_btn.config(state='normal')
        else:
            self.update_status("Không tìm thấy văn bản trong hình ảnh")

    def save_word_file(self):
        """Lưu văn bản thành file Word"""
        if not self.extracted_text:
            messagebox.showwarning("Cảnh báo", "Không có văn bản để lưu!")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".docx",
            filetypes=[("Word files", "*.docx")],
            title="Lưu file Word"
        )

        if filename:
            try:
                doc = Document()
                doc.add_heading('Văn bản được trích xuất từ hình ảnh', 0)
                doc.add_paragraph(f'Nguồn: {os.path.basename(self.image_path)}')
                doc.add_paragraph(f'Ngôn ngữ: {self.language_var.get()}')
                doc.add_paragraph('')
                doc.add_heading('Nội dung:', level=1)
                doc.add_paragraph(self.extracted_text)
                doc.save(filename)

                messagebox.showinfo("Thành công", f"Đã lưu file Word: {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu file: {str(e)}")

    def update_status(self, message):
        """Cập nhật trạng thái"""
        self.status_label.config(text=message)

    def show_error(self, error_message):
        """Hiển thị lỗi"""
        self.update_status("Có lỗi xảy ra!")
        messagebox.showerror("Lỗi", f"Lỗi: {error_message}")

    def run(self):
        self.root.mainloop()

def check_dependencies():
    """Kiểm tra thư viện"""
    required_packages = ['PIL', 'pytesseract', 'docx', 'tkinter']
    missing_packages = []

    try:
        from PIL import Image
    except ImportError:
        missing_packages.append('Pillow')
    try:
        import pytesseract
    except ImportError:
        missing_packages.append('pytesseract')
    try:
        from docx import Document
    except ImportError:
        missing_packages.append('python-docx')
    try:
        import tkinter
    except ImportError:
        missing_packages.append('tkinter')

    if missing_packages:
        print("❌ Thiếu thư viện:")
        for pkg in missing_packages:
            print(f" - {pkg}")
        print("Cài đặt bằng: pip install Pillow pytesseract python-docx")
        return False
    return True

def main():
    print("🚀 Khởi động chương trình...")

    if not check_dependencies():
        input("Nhấn Enter để thoát...")
        return

    try:
        pytesseract.get_tesseract_version()
        print("✅ Tesseract OCR đã sẵn sàng")
    except pytesseract.TesseractNotFoundError:
        print("❌ Không tìm thấy Tesseract OCR!")
        input("Nhấn Enter để thoát...")
        return

    app = ImageToWordConverter()
    app.run()

if __name__ == "__main__":
    main()