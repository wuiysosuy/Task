import pytesseract
from PIL import Image
import cv2
import numpy as np
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Đường dẫn đến tesseract (thay đổi đường dẫn nếu cần thiết)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Hàm tiền xử lý ảnh
def preprocess_image(image_path):
    # Mở ảnh
    image = cv2.imread(image_path)

    # Chuyển ảnh sang grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Tăng độ tương phản
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)

    # Áp dụng bộ lọc Gaussian để làm mịn ảnh
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Chuyển ảnh sang ảnh nhị phân
    _, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    return binary

# Hàm nhận diện văn bản từ hình ảnh và tạo file Word
def extract_text_to_word(image_path, output_path):
    # Tiền xử lý ảnh
    image = preprocess_image(image_path)

    # Nhận diện văn bản
    text = pytesseract.image_to_string(image)

    # Tạo tài liệu Word mới
    document = Document()

    # Lặp qua từng dòng văn bản và thêm vào tài liệu Word
    lines = text.split('\n')
    for line in lines:
        if line.strip():  # Bỏ qua dòng trống
            # Thêm dòng văn bản vào tài liệu Word
            paragraph = document.add_paragraph(line)

            # Định vị dòng văn bản dựa trên vị trí trong hình ảnh
            boxes = pytesseract.image_to_boxes(image).splitlines()
            for box in boxes:
                box_info = box.split()
                if box_info[0] in line:
                    left, top, right, bottom = map(int, box_info[1:5])
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    paragraph.paragraph_format.left_indent = Inches(left / 100)
                    paragraph.paragraph_format.top_spacing = Inches(top / 100)
                    break

    # Lưu tài liệu Word
    document.save(output_path)

# Đường dẫn đến hình ảnh cần xử lý
image_path = 'F:/zalofile/dataset/dataset/training_data/images/00040534.png'
output_path = 'output1.docx'

# Gọi hàm và tạo file Word
extract_text_to_word(image_path, output_path)
print("Đã tạo file Word thành công:", output_path)
