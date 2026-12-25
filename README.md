# JARVIS AI — Android APK source project

This project is a Kivy Android app intended to be packaged as an APK with Buildozer.
It includes a neon-style interface, ChatGPT API integration, English/Hindi/Odia
AI response selection, weather, Google web search, Android speech-recognition launch,
Android camera launch, and Android text-to-speech where supported.

## Important: APK vs source
This ZIP contains source code and a cloud build workflow. It is not itself an APK.
The included GitHub Actions workflow builds a debug APK in the cloud, so you can
start the build using your Android phone's browser. A PC is not required for the
GitHub Actions route, but a GitHub account is.

## Build an APK using only your phone
1. Download and extract this ZIP using your phone's file manager.
2. Sign in to GitHub or create an account.
3. Create a new repository, for example `jarvis-android`.
4. Upload all files and folders from this project to the repository root. Make sure
   `.github/workflows/build-apk.yml` is uploaded; hidden folders may need enabling.
5. Open the repository's **Actions** tab. Select **Build JARVIS Android APK**.
6. Tap **Run workflow** (or push to `main` to trigger automatically).
7. Wait for the workflow to finish successfully.
8. Open the completed workflow run, scroll to **Artifacts**, and download
   `JARVIS-debug-APK`. Extract it to get the `.apk`.
9. Tap the APK to install. Android may ask you to allow installation from that
   browser/file manager. Only install APKs you built and trust.

## API key
The app asks for your OpenAI API key at runtime. It is held in the app's current
memory session and is not compiled into the APK. Do not paste your key into GitHub,
source files, screenshots, or public chats. OpenAI API usage may incur charges.

## App commands
- `time` / `date`
- `open google` / `open youtube`
- `search [topic]`
- `weather [city]`
- Any other text is sent to ChatGPT in the selected language.

## Android integrations and limitations
- The voice button launches Android's speech recognition activity. Returning the
  recognized phrase into the app depends on Android activity-result integration;
  on some devices this starter may open the recognizer but not automatically fill
  the text field. Text input always works.
- The camera button launches the Android camera app. This starter does not implement
  continuous live camera preview or face identification.
- Text-to-speech uses Android's TTS engine when available. Hindi/Odia voices depend
  on installed Android speech voices and may need to be downloaded in system settings.
- Android may require microphone/camera permissions at first use.
- This is a debug APK workflow. A public release requires a separately configured
  signing key and release build; never commit signing credentials to GitHub.
- Buildozer and Android SDK/NDK versions can change. If a cloud build fails, inspect
  the Actions log; the build workflow may need dependency/version updates.

## Privacy and safety
Camera launch is user-initiated; the app does not identify people or upload camera
images. The app sends only the text prompt and API request to OpenAI. Weather uses
Open-Meteo. Search opens Google in the browser.
