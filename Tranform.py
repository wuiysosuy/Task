import easyocr
import cv2
import os
import zipfile
from io import BytesIO
from xml.etree.ElementTree import Element, SubElement, tostring

# ---- Cấu hình ----
IMAGE_PATH = "F:/zalofile/dataset/dataset/training_data/images/00040534.png"   # ảnh đầu vào
OUTPUT_DOCX = "output.docx"

# ---- 1. Nhận dạng OCR ----
reader = easyocr.Reader(['en', 'vi'], gpu=False)  # thêm ngôn ngữ nếu cần
results = reader.readtext(IMAGE_PATH)

# Lấy kích thước ảnh
img = cv2.imread(IMAGE_PATH)
h, w = img.shape[:2]

# ---- 2. Hàm chuyển pixel -> EMU (Word) ----
def px_to_emu(px):
    return int(px * 9525)  # 1 px ~ 9525 EMU ở 96 DPI

# ---- 3. Tạo XML cho từng TextBox ----
def create_textbox(text, left, top, width, height):
    shape = f"""
    <w:p>
        <w:r>
            <w:pict>
                <v:shape id="TextBox" style="position:absolute;left:{left}pt;top:{top}pt;
                width:{width}pt;height:{height}pt" type="#_x0000_t202">
                    <v:textbox inset="0,0,0,0">
                        <w:txbxContent>
                            <w:p>
                                <w:r>
                                    <w:t>{text}</w:t>
                                </w:r>
                            </w:p>
                        </w:txbxContent>
                    </v:textbox>
                </v:shape>
            </w:pict>
        </w:r>
    </w:p>
    """
    return shape

# ---- 4. Chuyển kết quả OCR sang XML ----
word_xml = ""
for (bbox, text, conf) in results:
    # bbox = [(x1,y1),(x2,y2),(x3,y3),(x4,y4)]
    x_min = min(p[0] for p in bbox)
    y_min = min(p[1] for p in bbox)
    x_max = max(p[0] for p in bbox)
    y_max = max(p[1] for p in bbox)
    width = x_max - x_min
    height = y_max - y_min

    # Chuyển pixel → point (1pt = 1/72 inch)
    # Giả sử ảnh DPI = 96: 1 px = 72/96 pt = 0.75 pt
    left_pt = x_min * 0.75
    top_pt = y_min * 0.75
    width_pt = width * 0.75
    height_pt = height * 0.75

    word_xml += create_textbox(text, left_pt, top_pt, width_pt, height_pt)

# ---- 5. XML của tài liệu Word ----
document_xml = f"""
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:v="urn:schemas-microsoft-com:vml"
            xmlns:w10="urn:schemas-microsoft-com:office:word">
  <w:body>
    {word_xml}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/> <!-- A4 -->
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>
"""

# ---- 6. Tạo file .docx (OpenXML = zip) ----
content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

word_rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
</Relationships>
"""

# Tạo file docx = zip
buf = BytesIO()
with zipfile.ZipFile(buf, "w") as docx:
    docx.writestr("[Content_Types].xml", content_types)
    docx.writestr("_rels/.rels", rels)
    docx.writestr("word/_rels/document.xml.rels", word_rels)
    docx.writestr("word/document.xml", document_xml)

with open(OUTPUT_DOCX, "wb") as f:
    f.write(buf.getvalue())

print(f"Đã lưu file Word: {OUTPUT_DOCX}")
