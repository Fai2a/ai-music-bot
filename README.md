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

## Masla: "An Application Control policy has blocked this file"
Windows ki Smart App Control SQLAlchemy ki compiled file block kar deti hai. Hal: SQLAlchemy ko bina compiled hisson ke install karein:
```
$env:DISABLE_SQLALCHEMY_CEXT = "1"
pip install --force-reinstall --no-deps --no-binary sqlalchemy sqlalchemy
```

## Google login set karna
1. https://console.cloud.google.com par naya project banayein.
2. **APIs & Services > OAuth consent screen** set karein (app ka naam, aap ka email).
3. **Credentials > Create credentials > OAuth client ID** > type: **Web application**.
4. **Authorized redirect URIs** mein yeh daalein: `http://127.0.0.1:5000/login/google/callback`
   (online jaane par apni website ka address bhi, maslan `https://aap-ki-site.com/login/google/callback`).
5. Client ID aur Client Secret `.env` mein `GOOGLE_CLIENT_ID` aur `GOOGLE_CLIENT_SECRET` mein daalein.
6. App ko `http://127.0.0.1:5000` se kholein (localhost se nahi), taake redirect address match kare.

## Tests chalana
```
pytest
```
