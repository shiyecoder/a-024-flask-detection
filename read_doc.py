# -*- coding: utf-8 -*-
"""
读取开题报告.doc文件，提取内容并保存为文本文件
"""
import subprocess
import os
import sys

def read_doc_with_antiword(doc_path, output_path):
    """使用antiword读取doc文件"""
    try:
        result = subprocess.run(['antiword', doc_path], capture_output=True, text=True)
        if result.returncode == 0:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result.stdout)
            return True
    except:
        pass
    return False

def read_doc_with_win32com(doc_path, output_path):
    """使用win32com读取doc文件（Windows环境）"""
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(doc_path))
        text = doc.Content.Text
        doc.Close()
        word.Quit()
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        return True
    except Exception as e:
        print(f"win32com读取失败: {e}")
        return False

def read_doc_with_textract(doc_path, output_path):
    """使用textract读取doc文件"""
    try:
        import textract
        text = textract.process(doc_path).decode('utf-8')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        return True
    except Exception as e:
        print(f"textract读取失败: {e}")
        return False

def read_doc_with_olefile(doc_path, output_path):
    """使用olefile读取doc文件中的文本"""
    try:
        import olefile
        ole = olefile.OleFileIO(doc_path)
        # 读取WordDocument流
        if ole.exists('WordDocument'):
            stream = ole.openstream('WordDocument')
            data = stream.read()
            # 尝试提取文本内容
            text_parts = []
            # 读取1Table或0Table流来获取文本
            for stream_name in ['1Table', '0Table']:
                if ole.exists(stream_name):
                    pass
            
            # 直接从二进制中提取unicode文本
            text = data.decode('utf-16-le', errors='ignore')
            # 清理文本
            cleaned = ''.join(c for c in text if c.isprintable() or c in '\n\r\t')
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            ole.close()
            return True
        ole.close()
    except Exception as e:
        print(f"olefile读取失败: {e}")
    return False

def read_doc_file(doc_path, output_path):
    """尝试多种方式读取doc文件"""
    print(f"正在读取文件: {doc_path}")
    
    # 优先使用win32com（Windows环境最可靠）
    if sys.platform == 'win32':
        print("尝试使用win32com读取...")
        if read_doc_with_win32com(doc_path, output_path):
            print(f"成功！内容已保存到: {output_path}")
            return True
    
    # 尝试textract
    print("尝试使用textract读取...")
    if read_doc_with_textract(doc_path, output_path):
        print(f"成功！内容已保存到: {output_path}")
        return True
    
    # 尝试antiword
    print("尝试使用antiword读取...")
    if read_doc_with_antiword(doc_path, output_path):
        print(f"成功！内容已保存到: {output_path}")
        return True
    
    # 尝试olefile
    print("尝试使用olefile读取...")
    if read_doc_with_olefile(doc_path, output_path):
        print(f"成功！内容已保存到: {output_path}")
        return True
    
    print("所有方法都失败了，请安装 pywin32: pip install pywin32")
    return False

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    doc_path = os.path.join(base_dir, '开题报告.doc')
    output_path = os.path.join(base_dir, '开题报告_内容.txt')
    
    if not os.path.exists(doc_path):
        print(f"文件不存在: {doc_path}")
        sys.exit(1)
    
    read_doc_file(doc_path, output_path)
