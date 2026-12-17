# QM Voice Studio V5 — User Manual

**How to use the bilingual narration studio**
Daily operation · Telugu and English · Offline voice cloning

This guide assumes the existing V5 installation is working. It covers using the application, not installing Docker, downloading models or modifying source code.

## 01 | Quick start

**Start the studio** from an Ubuntu terminal in the operational workspace:

```bash
cd ~/egit/VOICE_ENGINES
./studio/start.sh
```

Open **http://127.0.0.1:8765** in your browser. Keep the terminal open. Both engine containers start, but only one narration job should use the GPU at a time. Do not start another server or manual inference while a job runs.

<!-- figure:language -->

**Your first recording in six steps**

1. Select **Narration language**: Telugu · IndicF5 or English · Chatterbox Turbo.
2. Keep the default voice root and click **Refresh voices** if needed.
3. In Section 1, choose `male`, `female` or another available voice profile. Click **Preview reference** to hear the source voice.
4. Paste your narration text. Start with speed **1.00**, volume **0 dB**, pause **500 ms**. For Telugu choose Fast; English uses fixed Turbo.
5. Click **Generate narration**. Let the job finish, then listen to the audio player.
6. Click **Download WAV**. You can also find the job later under Narration history.

**Stop safely:** when no job or import is active, press Ctrl+C in the server terminal. Then run `./studio/stop.sh` from the operational workspace. Closing the browser alone does not stop the server or containers.

> Use `~/egit/VOICE_ENGINES` for daily work, not `/mgit/voice_engine`, which is the source-only Git checkout. No internet connection is required for the installed engines during normal operation.

<!-- page -->

## 02 | Create a narration

The page contains the language selector, Voice library, Narration history, Narration sections and the generation result. Select the language before you type; switching language can clear unsaved editor contents after confirmation.

<!-- figure:section -->

### One speaker or several

- For one speaker, fill Section 1 and generate.
- Click **+ Add section** for a different speaker, a new scene or a different delivery style. Select a voice and enter the text for each section.
- Sections are generated in the order shown and combined into one WAV. **Remove** deletes a section from the current editor, not the saved history or reference profile.
- The voice root applies to the whole job. A job can use different voices, but only one language. For a bilingual video, generate Telugu and English jobs separately and arrange them in your video editor.

**For long scripts:** split at paragraphs or scene boundaries; listen to a short sample first. The app accepts 1–100 sections and up to 20,000 characters per section; these are input limits, not promises of safe maximum narration length. English automatically splits text into smaller chunks (160-character initial limit). Telugu does not use that English chunking strategy; keep its sections short. Preserve a separate copy of your script before refreshing or changing languages.

<!-- page -->

## 03 | Set the delivery controls

| Control | Available values | Practical use |
|---|---|---|
| Speed | 0.75–1.25; step 0.05 | 1.00 normal; 0.85 calm; 1.15 brisk |
| Volume | -12 to +6 dB; whole dB | 0 unchanged; +2 emphasis; -2 softer |
| Pause after | 0–10,000 ms | 300–500 ms between ideas; 1,000 ms scene break |
| Telugu quality | Fast · 16 steps; Quality · 32 steps | Fast for previews; compare Quality for final delivery |
| English inference | Turbo (fixed) | No separate quality mode |

English speed adjustment uses pitch-preserving FFmpeg processing; Telugu uses the model's native speed control. Volume changes affect the selected section. Final peak protection may reduce the entire waveform to keep peaks at or below -1 dBFS; it does not automatically boost quiet audio or equalize every speaker. The requested pause is appended after the section, including the final section, in addition to any natural silence already generated.

### Delivery presets

The preset menu changes **speed and pause only**. It does not select a voice, alter volume or instruct the model to feel an emotion.

| Preset | Speed | Pause |
|---|---:|---:|
| Energetic opening | 1.15 | 300 ms |
| Neutral | 1.00 | 400 ms |
| Educational | 0.90 | 500 ms |
| Calm | 0.85 | 600 ms |
| Suspenseful pacing | 0.90 | 900 ms |
| Custom | Set manually | Set manually |

### Suggested starting point for Quantum Mind videos

| Scene | Speed | Volume | Pause |
|---|---:|---:|---:|
| Opening hook | 1.10 | +1 dB | 500 ms |
| Scientific explanation | 0.95 | 0 dB | 500 ms |
| Suspense or reveal | 0.85 | 0 dB | 900 ms |
| Closing line | 1.00 | -1 dB | 500 ms |

These are suggested editing settings, not tested optimum values. Adjust by listening to the generated recording.

<!-- page -->

## 04 | Expressions and storytelling

English Chatterbox Turbo supports nine tested expression tags. Place the cursor in the narration text and click an expression button, or type the tag exactly as shown. Use them sparingly so they sound natural.

| Tag | Intended action |
|---|---|
| `[laugh]` | Laughter |
| `[chuckle]` | A brief amused laugh |
| `[gasp]` | A surprised intake of breath |
| `[sigh]` | A sigh |
| `[clear throat]` | Throat clearing |
| `[cough]` | A cough |
| `[groan]` | A groan |
| `[sniff]` | A sniff |
| `[shush]` | A shushing sound |

### Example: two-speaker English narration

**Section 1 — male; speed 1.00; volume 0; pause 600 ms**

> Have you ever wondered how the universe really works? [chuckle] The answer might surprise you.

**Section 2 — female; speed 0.90; volume +1; pause 900 ms**

> [gasp] Imagine a particle existing in two states at once! Quantum mechanics challenges our intuition.

### Example: Telugu narration

**Section 1 — male; speed 0.95; volume 0; pause 500 ms; Fast**

> క్వాంటమ్ మైండ్ కి స్వాగతం. ఈ విశ్వంలో ఎన్నో అద్భుతమైన రహస్యాలు ఉన్నాయి.

For Telugu, use natural punctuation, short sentences and a reference recording with the intended delivery. Do not paste English expression tags into Telugu text expecting the same behavior. For either language, a calm or energetic reference may influence the delivery, but profile names are only names, not learned emotion commands. V5 does not provide full emotion sliders or fine-tuning. Check the pronunciation, missing words, expression placement and transitions before using the audio in a video.

<!-- page -->

## 05 | Create a custom voice profile

Use only a recording you have permission to clone and use for your intended output. A clean single-speaker clip of roughly 10 seconds, without music, overlapping speech or heavy noise, is a good starting point.

<!-- figure:profile -->

1. Select the target language. Expand **Manage voice profiles**, then click **New profile**.
2. Enter a relative **Profile path**, such as `people/my_narrator/calm`. Do not enter the full workspace path here.
3. Choose a reference audio or video file (up to 200 MB). Enter the start time and clip duration in seconds; e.g., start **12**, duration **10** selects approximately 00:12–00:22.
4. Click **Extract & preview clip**. Listen to the exact extracted audio. If you change the file or clip settings, extract again.
5. For Telugu, enter the exact words heard in the clip in `reference.txt` via the transcript field. For English, the transcript is optional and is not used as conditioning.
6. Confirm the permission checkbox and click **Save voice profile**. The library refreshes automatically. Choose the new profile in a narration section and generate a short test.

Import extracts the first audio stream and converts it to 24 kHz mono 16-bit PCM WAV. Duration is 1–30 seconds. It does not transcribe speech, remove music or separate speakers.

<!-- page -->

## 06 | Organize and update voices

The default roots are `voices/telugu` and `voices/english`. Keep references separate by language. Folders may be nested to organize speakers and delivery styles.

```text
voices/
  telugu/
    male/
      reference.wav
      reference.txt
    people/my_narrator/calm/
      reference.wav
      reference.txt
  english/
    female/
      reference.wav
    people/my_narrator/energetic/
      reference.wav
```

The example voice ID `people/my_narrator/calm` is relative to the chosen root. New profiles use `reference.wav`; existing legacy files named `<folder>_reference.wav` are supported. Telugu also requires a nonempty exact `reference.txt`. English may omit it. Avoid symbolic links and use standard nested folder names. A profile folder name such as `energetic` does not change model behavior by itself.

### Update an existing profile

1. Select the language and refresh its library. In Manage voice profiles, select the existing profile and click **Load profile**.
2. To replace the recording, choose a new source, set the clip range and extract and preview it. For a transcript-only update, leave the source file empty.
3. Correct the transcript if necessary. Telugu requires the actual spoken words. English notes may be left blank.
4. Tick **Allow updating an existing profile (backup first)** and confirm permission. Click **Save voice profile**.
5. Preview the reference and test a new narration. A backup of the previous profile is saved under `studio/voice_backups/` with its profile metadata.

Updating a voice changes future generation, not previous WAV files. The application does not provide a dedicated profile delete or restore button. Keep important references backed up separately; recover files manually only when the studio is idle and you have verified the correct profile path. Do not delete a voice used by a saved script if you want to reopen that script later.

<!-- page -->

## 07 | Save, replay and reuse narrations

<!-- figure:history -->

After clicking **Generate narration**, the log shows progress and the job status. `completed` means the result is available; `failed` means you should read the error in the log. Listen to the result and use **Download WAV** to save a copy to your browser's download location.

### Narration history

- Click **Refresh history** to list saved jobs from both languages. Each entry shows the date/time, language, section count, status and a short job ID.
- Choose a completed job and click **Play saved audio**. Use **Download saved WAV** to export the existing audio without regenerating it.
- Click **Reopen script** to restore the saved language, root, voices, text and section settings. Confirm that the current editor may be replaced. Older Telugu jobs without a stored root may prompt you to confirm the voice root.
- If a required voice is missing, restore that profile or recreate the script using an available voice. A job marked `no saved audio` may still have its script; reopen it and generate again if the voices exist.
- Editing a reopened script and generating creates a new job; it does not overwrite the previous recording. History persists across normal restarts.

### Where your files live

Paths below are relative to `~/egit/VOICE_ENGINES`.

| Folder | Content |
|---|---|
| `output/telugu/` | Generated Telugu WAV files |
| `output/english/` | Generated English WAV files |
| `studio/jobs/` | Saved narration JSON scripts and settings |
| `voices/` | Your private voice reference profiles |
| `studio/voice_backups/` | Prior versions of updated profiles |

Audio is 24 kHz, mono, 16-bit PCM WAV. The server uses unique job IDs for filenames. For video production, copy/download the selected WAV and give the copy a descriptive name (e.g. `episode_01_intro_en.wav`). Keep the original in place if you want history playback to work. Back up the private folders locally; never upload recordings, jobs or model caches to the public Git repository.

<!-- page -->

## 08 | Troubleshooting and daily checklist

| Problem | What to do |
|---|---|
| Browser cannot open the studio | Run `./studio/start.sh` from the operational workspace. Keep the terminal open; use the exact localhost URL. |
| Voice missing / wrong library | Choose the right language, use its default root, and click Refresh voices. Check the required WAV and Telugu transcript. |
| Cannot save a profile | Confirm permission, choose a path, extract the selected clip, supply Telugu transcript, and enable replacement only if updating. |
| Clip extraction fails | Check file size, audio track and clip times. Try a readable local file and a shorter clip; extract again after changing settings. |
| Generation already running | Wait for the current job. Do not submit another job from a different server or terminal. |
| CUDA unavailable / out of memory | Let the job finish or fail. Check GPU access, avoid simultaneous inference and retry with shorter sections. If required, restart the affected engine when idle. |
| Audio sounds wrong | Verify the reference, exact Telugu transcript, language and text. Try smaller sections and compare speed or quality settings. |
| Saved audio missing | Reopen the script if possible, restore the matching profile and regenerate. Do not rename original output files. |

### Optional health checks on Ubuntu

```bash
docker ps --format 'table {{.Names}}\t{{.Status}}'
nvidia-smi
```

Both `qm-voice-telugu-gpu` and `qm-voice-english-gpu` should be running while the studio is in use. Both are configured with network mode `none`. If a job fails, save the error log before restarting. Do not delete containers, weights or reference libraries to fix an ordinary playback or generation problem.

### Before publishing a narration

- Confirm the recording rights, correct language and intended voice.
- Listen to the entire result: words, expressions, speaker transitions, pauses and volume.
- Download and name a production copy; preserve the saved job and original WAV.
- Stop the studio only after active jobs and imports finish.

**Known limits:** a 205.23-second English stress test passed on the 4 GB Quadro P2000, but substantially longer production jobs and watermark detectability after audio processing are not verified. The shared job lock applies only inside one web server. Use the separate V5 installation/recovery manual for advanced repair or rebuild instructions.
