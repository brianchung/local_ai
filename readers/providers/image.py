def extract(path):
    import subprocess
    try:
        return subprocess.run(['tesseract',str(path),'stdout'],capture_output=True,text=True,check=True,timeout=120).stdout
    except FileNotFoundError as exc:
        raise RuntimeError('Install Tesseract OCR first') from exc
