# BharatHealth AI • Understanding, without barriers.

The film follows a question across four language modes and into a comparison. The reader follows a citation back to its source. A copper fold becomes four etched planes, then settles behind the brand mark. The captured product is the [public educational assistant](https://bharathealth-ai.vercel.app/#assistant). This is a promotional film for an educational research prototype. Independent clinical and multilingual validation remains pending.

## Release package

Use the 87-second 3840 × 2160 master for presentations and YouTube, the 1920 × 1080 social file for a smaller transfer, the 39-second 1080 × 1920 edit for vertical feeds and the 15-second horizontal teaser for short previews. The poster pair is in posters. The English SRTs provide optional descriptive captions for music, interface events and primary titles. The main SRT works with both long editions. The film uses original instrumental sound design without speech. In a player, load the matching sidecar as needed. For social platforms use the caption upload facility and inspect placement against the titles.

## Timing and design

| Master seconds | Picture and sound |
| --- | --- |
| 0–8.35 | Traveling light across a mesh of 29 curved copper leaves. An opening note, a slow rise and two lines of type. |
| 8.35–17.40 | English, Hindi, Hinglish and Tamil questions align on ivory. Plucked notes arrive with each line. |
| 17.40–27.60 | The public homepage enters in perspective and rotates to reveal the identity. Bass and pad open up. |
| 27.60–43.60 | Real composer, comparison, contextual focus, prevention and multilingual answers. The typing reveal and motion are editorial reconstructions using captures. Cuts omit waits and do not measure response latency. |
| 43.60–57.60 | A stylized diagram of guardrails, context, retrieval and evidence. Each plane receives the signal in order. It illustrates the public pipeline. |
| 57.60–67.20 | A citation opens the WHO source summary. A synthetic request for a dose shows the actual refusal. |
| 67.20–76.80 | Each dot represents one position in an aggregate count. Six extra dots illustrate the net change in top-three hits. They do not identify particular queries. |
| 76.80–87 | The leaf motif recedes. Four notes resolve under the signature, address and disclosure. |

Portrait uses fresh mobile captures and separate staging. The teaser has its own timing and arrangement. The architecture illustration and the benchmark visualization are motion graphics. They do not claim to depict internal telemetry.

## Rebuild

Production was rendered with Python 3.11, Microsoft Edge, OpenGL 3.3+ on Intel Iris Xe and a private Python environment. The video pipeline uses no web service. Run the following from marketing/launch-film. In a repository checkout first run `npm ci --prefix frontend` and `npm run build:live --prefix frontend` at the repo root to populate the licensed font assets. The editable ZIP already includes the required WOFF2 files, licenses, mark and public captures in the expected relative layout.

```powershell
uv venv ../../.local/filmtools --python 3.11
uv pip install --python ../../.local/filmtools/Scripts/python.exe -r requirements-film.txt
$film = (Resolve-Path ../../.local/filmtools/Scripts/python.exe).Path
& $film score.py master
& $film film.py master 2
& $film film.py master 2 poster
& $film score.py vertical
& $film film.py vertical 1
& $film film.py vertical 1 poster
& $film score.py teaser
& $film film.py teaser 1
& $film check.py tag-master tag-vertical tag-teaser encode tag-social
& $film check.py master social vertical teaser
& $film check.py sample-master sample-social sample-vertical sample-teaser
& $film soundcheck.py
# Optional delivery from the full repository into a new folder
& $film package.py "$env:USERPROFILE\Downloads\BharatHealth-AI-Launch"
```

Render to a fresh working copy to protect existing exports. Stage coordinates are logical 1920 × 1080 or 1080 × 1920. The number after the cut selects native pixel scale. Sample a sequence with `& $film film.py master 1 2.5 12 24 36 52 62 74 83`. Type plates cache under work/type. Use a fresh cache after font or drawing changes. Real-time clock speed does not affect frame positions. The film sources are code-based, without a proprietary editor timeline.

## Inputs and rights

- Original project mark from frontend/public/mark.svg. Public site captures contain the existing project artwork and rendered controls. See [asset decisions](../../docs/ASSET_LICENSES.md). No reference campaign, third-party video footage, voice samples, commercial music, model files or private data are bundled.
- Newsreader, DM Sans, Noto Sans Devanagari and Noto Sans Tamil via Fontsource under SIL OFL 1.1. Chromium shapes the glyphs. The editable package includes the font license notices. The campaign uses the supplied native-script questions. Rendering was visually checked. No independent translation review is claimed.
- capture.py and portrait.py are optional acquisition tools using Edge and Playwright. Re-running contacts the live site, sends only the listed synthetic examples and overwrites the relevant captures. Use a separate copy, inspect layout changes and check all crops before publishing. The reference images preserve the product's source attribution. The source panel displays the product summary and its external link. No endorsement is implied.
- The [research result](../../docs/PHASE5.md) concerns the local 43-passage experiment with 75 held-out positives. Direct E5 had 68 top-three hits and translation first had 74. [Deployment parity](../../docs/DEPLOYMENT_PARITY.md) explains public ranking over precomputed vectors. Neither Gemini nor IndicTrans2 runs on the public site.
- The Fold is a programmatically written 100 BPM original score. NumPy oscillators, detuning, synthesized percussion, filtered noise, envelope automation, stereo placement and convolution produce the score, atmospheres, clicks, impacts and sonic logo. No sample packs. The four stereo float WAV layers sum before bus saturation and two-pass loudness processing. The final mix is 24-bit 48 kHz stereo PCM. Short cuts have their own mixes.
- FFmpeg via imageio-ffmpeg runs as an external executable with libx264 and AAC. No encoder binary is redistributed. Python dependencies are listed in requirements-film.txt, separate from the application. No paid assets or infrastructure.

## Verification

H.264 High, 30 fps CFR, SDR BT.709, 4:2:0, fast-start MP4. Master and short cuts use CRF 16 with 256 kbps AAC. The full-length social file uses a Lanczos downscale, CRF 19, an 8 Mbps rate ceiling and 192 kbps AAC. The tag operation writes explicit BT.709 metadata without recompressing picture or audio.

[Measured values](verification.json) come from full-stream decoding. check.py counts video frames, checks every presentation timestamp, measures decoded audio with FFmpeg loudnorm and flags near-black frames via downsampled luma. soundcheck.py correlates the mono sum with the original WAV near the start, middle and end and measures stereo channel correlation. Representative encoded frames were inspected visually including transitions, native scripts, attribution and the URL. No physical speaker, headphone or native-device playback review was available. The master and stems remain local to avoid committing large binary exports.
