import pytesseract
from PIL import Image
import easyocr
import numpy as np

def RunTesseract(file):
    pytesseract.pytesseract.tesseract_cmd = r"D:\\Program Files\\Tesseract-OCR\\tesseract.exe"
    img = Image.open(file)
    #img.show()
    # lang='chi_tra'
    # lang='eng'
    # lang='kor+eng'
    value = pytesseract.image_to_string(img, lang='chi_tra')
    return value

def RunEasyOcr(file):
    img = Image.open(file)
    #img.show()
    img_np = np.array(img)
    reader = easyocr.Reader(['ch_tra', 'en'], gpu = True)
    result = reader.readtext(img_np, detail = 0)
    return result
