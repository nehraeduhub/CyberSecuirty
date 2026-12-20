# Cyber Rakshak: Android app

The Android app is the same web game (`../cyber-jaal-game`), packed inside an app with [Capacitor](https://capacitorjs.com).

- Every file is inside the app: the 3D town, the levels, and the audiobook with its 10 stories.
- It works offline from the first start.
- It opens full screen and sideways (landscape). The screen stays on while the app is open.
- App id: `in.techguardians.cyberrakshak`. App name: **Cyber Rakshak**.
- Size: about 78 MB of game files, so the APK is about 80 MB. That is under Play's 200 MB limit for an app bundle.

## Update the app after changing the game

1. Make the web build in `../cyber-jaal-game`, the same as for the Hostinger zip. It must not be the DEBUG build:
   ```bash
   bash tools/src/build.sh
   (cd tools/i18n && node build.js)
   bash tools/voice/build.sh
   ```
2. Copy the game into the app and sync it. Capacitor needs Node.js 24 or newer.
   ```bash
   npm install
   npm run sync        # copies the game to www/, then runs: npx cap sync android
   ```

## Build the APK (to test on a phone)

You need Android Studio, or the Android SDK command-line tools, and JDK 21.

```bash
cd android
./gradlew assembleDebug
# the APK: android/app/build/outputs/apk/debug/app-debug.apk
```

Copy the APK to a phone and install it. Allow "install unknown apps" for the file manager.

The other way: open the `android` folder in Android Studio, then choose Build → Build APK(s).

## Release for the Play Store

1. Make an upload key. Do this once. Keep the file and its passwords safe, and never commit them.
   ```bash
   keytool -genkey -v -keystore cyber-rakshak-upload.jks -keyalg RSA -keysize 2048 -validity 10000 -alias upload
   ```
2. Before every release, raise `versionCode` (1, 2, 3…) and `versionName` in `android/app/build.gradle`.
3. Build the signed bundle (`.aab`): in Android Studio, choose Build → Generate Signed App Bundle.
4. In the Play Console, create the app and upload the `.aab`. Fill in the checklist in `../cyber-jaal-game/APP.md`: privacy policy, data safety, content rating, screenshots.

## Web and app together

| Where | What players get |
|---|---|
| Website (Hostinger) | `cyber-jaal-hostinger.zip`: open it in any browser. It can also be installed from the browser menu, "Add to Home screen". |
| Android app | This project: install it from the Play Store, or install the APK directly. |

Both run the same game files. After changing the game, update both:
- Upload a new zip to Hostinger.
- Run `npm run sync`, build again, and release a new version with a higher `versionCode`.
