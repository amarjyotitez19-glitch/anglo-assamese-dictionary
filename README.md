# ইংৰাজী-অসমীয়া অভিধান (Anglo-Assamese Offline Dictionary)

Offline Android dictionary app built with a single-file HTML/IndexedDB engine and compiled into an Android APK via GitHub Actions + Capacitor.

## Quick Setup on GitHub
1. Extract the ZIP archive.
2. Upload `index.html` and `.github/workflows/build-apk.yml` to your GitHub repository (ensure "Show hidden files" is enabled on your file manager so `.github` is visible).
3. Open the **Actions** tab on GitHub and wait ~3 minutes for **Build Android APK** to finish.
4. Download `Anglo-Assamese-Dictionary-APK` from the completed workflow artifacts and install `app-debug.apk`.

## Importing Large Wordlists
Open the **Data** tab inside the app and select any `.json`, `.jsonl`, or `.csv` lexicon file. A ready-to-test `sample-dictionary.jsonl` is included in this package.
