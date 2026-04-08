import argparse
import os
import subprocess
import sys
from PyPDF2 import PdfMerger

def find_browser():
    """寻找系统里现成的 Chrome 或 Edge 浏览器"""
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

def main(files, pdf_name):
    browser_exe = find_browser()
    if not browser_exe:
        print("严重错误：在你的电脑上找不到 Chrome 或 Edge 浏览器！")
        sys.exit(1)
        
    print(f"检测到浏览器引擎: {browser_exe}")
    
    pdfs = []
    for f in files:
        base_name = os.path.splitext(f)[0]
        html_file = os.path.abspath(base_name + ".html")
        out_pdf = os.path.abspath(base_name + ".pdf")
        
        # 1. 用自带的 jupyter 转成 HTML (100% 不会报错)
        print(f"1. 正在将 {f} 转换为 HTML...")
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "html", f], check=True)
        
        # 2. 调用 Chrome/Edge 的无头模式(后台运行)直接把 HTML 打印成 PDF
        print(f"2. 正在调用浏览器渲染 {base_name}.pdf...")
        # 必须使用绝对路径，否则浏览器命令行可能会报错
        chrome_cmd = [
            browser_exe,
            "--headless",
            "--disable-gpu",
            "--run-all-compositor-stages-before-draw",
            f"--print-to-pdf={out_pdf}",
            html_file
        ]
        subprocess.run(chrome_cmd, check=True)
        
        if os.path.exists(out_pdf):
            pdfs.append(out_pdf)
            print(f"成功生成: {out_pdf}")
        
        # 删掉临时的 HTML 网页
        if os.path.exists(html_file):
            os.remove(html_file)

    print("\n3. 正在合并所有 PDF...")
    merger = PdfMerger()
    for pdf in pdfs:
        merger.append(pdf)
    
    final_pdf_path = os.path.abspath(pdf_name)
    merger.write(final_pdf_path)
    merger.close()
    
    # 删掉临时的零散 PDF
    for pdf in pdfs:
        if os.path.exists(pdf):
            os.remove(pdf)
            
    print(f"\n大功告成！你完美的中文版作业已生成在: {final_pdf_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--notebooks", type=str, nargs="+", required=True)
    parser.add_argument("--pdf_filename", type=str, required=True)
    args = parser.parse_args()
    
    main(args.notebooks, args.pdf_filename)