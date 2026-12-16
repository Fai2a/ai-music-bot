# AI Music Bot 🎵

AI se instrumental music banane wali website (sitar, tabla, piano, guitar waghera).

## Kaise chalayein (Windows PowerShell)

1. Virtual environment banayein (sirf pehli baar):
   ```
   python -m venv venv
   ```
2. Usay activate karein:
   ```
   .\venv\Scripts\Activate.ps1
   ```
3. Libraries install karein:
   ```
   pip install -r requirements.txt
   ```
4. `.env.example` ko copy karke `.env` banayein aur apni keys bharein.
5. App chalayein:
   ```
   python app.py
   ```
   Phir browser mein kholein: http://127.0.0.1:5000

## Tests chalana
```
pytest
```
