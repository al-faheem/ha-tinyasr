# Compare recognition settings locally

Does a wider beam help *your* short commands? Replay the same clips through Home Assistant's speech-to-text endpoint. The optional [Python script](tools/evaluate.py) only requests transcription. It never sends text to Assist or calls a device service. It requires Python 3.10+ and the standard library, outside the app.

## Prepare a small test set

1. Record consenting speakers close to the microphone and across the room. Include ordinary commands, easily confused words and commands unrelated to the change. Reserve a few different phrases for a final check. Keep synthetic and human results separate.
2. Save each utterance as an uncompressed mono, 16-bit PCM WAV at 16 kHz, up to 30 seconds. Keep the recordings and references outside this repository. For example, convert a recording with `ffmpeg -i input.wav -ac 1 -ar 16000 -c:a pcm_s16le clip01.wav`.
3. Make a UTF-8 CSV with paths relative to the CSV file. Write the expected words before looking at predictions. Quote any field containing a comma.

```csv
file,text
clip01.wav,Turn on the light
clip02.wav,Turn off the light
```

## Run one pass

Find the TinyASR entity under **Settings → Devices & services → Wyoming Protocol**. Check that the selected entity is your local TinyASR instance. Use the language of the recordings and preload it first. Keep `log_text` off. From the repository root, replace the example values below with your own.

```sh
python tools/evaluate.py /path/to/clips.csv https://ha.example.org stt.tinyasr en
```

Enter a Home Assistant long-lived access token at the hidden terminal prompt. Use only a trusted Home Assistant address. Prefer HTTPS because plain HTTP sends both the token and audio unencrypted. Revoke a temporary test token afterwards. The script prints only aggregate scores, follows no redirects and stops on a failed request. A successful empty transcript counts as a miss. An empty result alone does not establish that the voice detector rejected the audio.

## Compare passes

Record the current app options. Hold threads, language, microphone, clips and machine load as constant as possible. Change only `beam`, restart **just the app** after each change and wait for it to be ready. Each pass discards one warm-up request. Try three passes per setting in rotated order, for example 2/4/6, 4/6/2, 6/2/4. Restore the original settings afterwards.

| App version / CPU | Language | Clips / distinct phrases | Threads | Beam | Pass | Exact | Empty | WER | Median ms | P90 ms | RTF |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | |

- **Exact** counts matching word sequences. Both sides use Unicode case folding and NFC normalization, replace punctuation with spaces and split on whitespace. Numbers and abbreviations stay as written. For languages without word spaces, use an appropriate tokenizer or a character metric instead.
- **Word error rate (WER)** is total word insertions, deletions and substitutions divided by total reference words. Empty predictions cost all reference words. A single wrong direction or room can matter even at low WER.
- **Median** and **P90** (nearest rank) time complete requests, including the network and Home Assistant. **Real-time factor (RTF)** is total request time divided by total audio duration. These measurements exclude recording, wake word detection and speech synthesis.

Compare each pass separately. Repeating the same phrases helps measure timing variation but adds no new speakers or phrases. Check promising settings on the reserved phrases. Share aggregate results and the conditions you used. Keep names, transcripts, audio, server URLs and credentials private.
