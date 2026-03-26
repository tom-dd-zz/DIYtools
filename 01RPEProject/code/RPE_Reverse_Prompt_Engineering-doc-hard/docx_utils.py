import os
import mammoth
from docx import Document

class DocxHandler:
    @staticmethod
    def read_full_docx(file_path):
        """【完整版】读取整篇文档，不丢失任何内容"""
        try:
            with open(file_path, "rb") as docx_file:
                result = mammoth.extract_raw_text(docx_file)
                return result.value
        except Exception as e:
            print(f"读取失败：{e}")
            return ""

    @staticmethod
    def save_to_docx(text, output_path):
        """自动编号保存到 output"""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        base_name, extension = os.path.splitext(output_path)
        counter = 1
        final_path = output_path

        while os.path.exists(final_path):
            final_path = f"{base_name}_{counter}{extension}"
            counter += 1

        try:
            doc = Document()
            for line in text.split("\n"):
                if line.strip():
                    doc.add_paragraph(line.strip())
            doc.save(final_path)
            print(f"✅ 已保存：{final_path}")
            return final_path
        except Exception as e:
            print(f"保存失败：{e}")
            return None