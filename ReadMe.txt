On Windows OS
Create virtual environment
	python -m venv .venv
Activate virtual environment
	. .\.venv\Scripts\activate
Install requirements
	pip install -r requirements
Generate .EXE file
	pyinstaller -F GenerateTotals.py
Find it in ./dist directory
	GenerateTotals.exe