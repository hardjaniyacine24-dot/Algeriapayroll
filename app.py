
name: Build Algeria Payroll Windows

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  build:
    runs-on: windows-latest

    steps:
      - name: Download source
        uses: actions/checkout@v4

      - name: Install Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install pyinstaller fpdf2 arabic-reshaper python-bidi matplotlib

      - name: Build application
        run: |
          python -m PyInstaller --noconfirm --clean --windowed --onefile --name AlgeriaPayroll --add-data "Amiri-Regular.ttf;." --hidden-import=fpdf --hidden-import=arabic_reshaper --hidden-import=bidi.algorithm --hidden-import=matplotlib.backends.backend_tkagg --collect-all matplotlib app.py

      - name: Install Inno Setup
        run: choco install innosetup --yes --no-progress

      - name: Build installer
        shell: pwsh
        run: |
          $iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
          if (!(Test-Path $iscc)) {
            throw "Inno Setup compiler not found"
          }
          & $iscc installer.iss

      - name: Upload Windows files
        uses: actions/upload-artifact@v4
        with:
          name: AlgeriaPayroll-Windows
          path: |
            dist/AlgeriaPayroll.exe
            installer_output/AlgeriaPayroll_Setup.exe
