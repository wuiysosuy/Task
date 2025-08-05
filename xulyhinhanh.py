import cv2
from PIL import Image
import numpy as np

image_path = 'F:/zalofile/dataset/dataset/training_data/images/0060262650.png'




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


def enhance_document(img_path):
    # Đọc ảnh
    img = cv2.imread(img_path, 0)  # 0 = grayscale
    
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

img = enhance_document(image_path)
