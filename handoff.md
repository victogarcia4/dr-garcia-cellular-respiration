# Cellular Respiration handoff

## Chapter 4 navigation · December 14, 2026

[Production](https://dr-garcia-cellular-respiration.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-cellular-respiration)

The [Chapter 4 Metabolism home](https://dr-garcia-chapter-4.netlify.app/) lists five lessons. Each lesson links to the other four and the chapter home. Keep navigation within Chapter 4.

The instructor portrait is 30% smaller in both dimensions in the footer (4.9 rem) and closing credits (161 pixels at 1080p). The earlier master and web video are backed up locally under `production/cache/credit-update`. Audio and subtitle stream contents, frame counts and timing were checked against the originals. The current master and upload ZIP stay local. The repository contains the 720p web video and source.

| Current file | Bytes | SHA-256 |
| --- | ---: | --- |
| `Video/Cellular Respiration.mp4` | 192,195,407 | `94476b49cf410bf8c9bbb2f19c950f5dc0cd0f87ca4e274a74a24f2db39d8c06` |
| `app/media/respiration.mp4` | 67,358,930 | `4b1bf644c57b301e9ddc425224ccf854fe591f2fb40503567d2061ad56800ddb` |

The `cellular-respiration-netlify.zip` archive was rebuilt and checked against the app files. Chrome checks covered link targets, keyboard focus, a 320 to 1366 pixel viewport range, 200% text, extra letter spacing and high contrast. Human review of the science, speech, captions, screen reader behavior and physical mobile devices remains open.

## Previous releases

The following records describe earlier versions. Use the file sizes, checksums and navigation above for this release.

## Chapter 4 update · December 14, 2026

[Production](https://dr-garcia-cellular-respiration.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-cellular-respiration)

Share [Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) with students. The header now links to the chapter home and the other three lessons, including [DNA versus RNA](https://dr-garcia-dna-versus-rna.netlify.app/). The current lesson is marked. This release changes navigation only. The original animation and activities are unchanged.

The Desktop folder is `Metabolism`. The refreshed local archive is `cellular-respiration-netlify.zip`. Netlify publishes the app directory through the GitHub connection on main. In Chrome, all four outgoing links and the four incoming routes worked by keyboard. Checked layouts at 320, 390, 768 and 1366 CSS pixels with default settings and with 200% text, expanded spacing and high contrast. Physical-device and assistive-technology review remain open.

## Original production notes

Prepared December 13, 2026 for Dr. Victor Garcia Martinez, MSN-FNP, RN, Associate Professor, Lone Star College-North Harris.

## Files and delivery

- Open **Video/Cellular Respiration.mp4** for the local 1920 × 1080 master. It runs 2 minutes 35 seconds with 3,717 frames at 24 fps, H.264 video, mono AAC narration, selectable English text and nine chapters including credits. Its size is 192,225,206 bytes. The Video folder also has a sidecar VTT and descriptive text transcript.
- Open **app/index.html** for the self-contained study app. The GitHub copy includes **app/media/respiration.mp4**, a 1280 × 720 fast-start encode of the same program (67,413,090 bytes). Web captions are a separate WebVTT track. The player also displays the current sentence below the video. When opened directly from disk in Chrome, a local caption fallback uses the 30 narrated sentences.
- [Repository](https://github.com/victogarcia4/dr-garcia-cellular-respiration) uses main. The local master exceeds the ordinary GitHub file limit, so the repo contains the web encode and production scripts. Keep the Video folder with the local project or back it up separately. Course originals, the supplied skill package, raw structure downloads, model weights and intermediate renders are excluded from Git.
- Netlify serves the repository with publish directory **app** and no build command. The release record above supersedes the original local-only delivery.

## Instructional decisions

The outline and slides teach traditional ATP accounting. The film uses about 30–32 ATP in a human cell. The app explains the 36-ATP course estimate and shuttle dependence. Faculty should confirm the preferred assessment convention before assigning it. The film follows the aerobic pathway. The low-oxygen activity explains why reducing pyruvate to lactate permits glycolysis to continue.

The visual is an original 3D teaching model with depth, lighting and reconstructed molecular geometry. The cutaway simplifies anatomy and kinetics for teaching. Gold markers count carbons, without depicting all atoms, bonds or isotope fate. Phosphates on ATP appear violet. The protein views show a membrane in section with matrix below. Amber protons move up through pumps and down through synthase. Turquoise points summarize electron transfers. The path omits intermediate carriers and complex II. Carbon counts and reaction totals appear in text. The rotor motion is illustrative.

## Source trail

- Supplied Ch 04.docx.doc.md, section 4.4, and Shier_Holes_HumanA&P_15e_Chap004_PPT.pptx, slides 17–29, guided the sequence and vocabulary. Chapter 3 and 4 Cells and Metabolism.pdf, p. 15, supplied the organelle and muscle context.
- [Alberts et al., The Mitochondrion](https://www.ncbi.nlm.nih.gov/books/NBK26894/) explains electron transport, chemiosmosis and yield. [Mookerjee et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5409486/) discuss cytosolic shuttles and yield assumptions.
- Gemmi reads the alpha-carbon coordinates of RCSB PDB [1U0F](https://www.rcsb.org/structure/1U0F) and [1CTS](https://www.rcsb.org/structure/1CTS) for enzyme context, [5GUP](https://www.rcsb.org/structure/5GUP) for the porcine respiratory supercomplex, and [5FIJ](https://www.rcsb.org/structure/5FIJ) for bovine ATP synthase. The renderer separates complexes I, III and IV and colors subunits for clarity. The coordinate sets represent several mammalian species.
- Kokoro v1.0 ONNX used voice af_heart, en-us, speed 1.02. The instructor image and campus logo came from the supplied Lone Star teaching assets. No endorsement, institutional approval or rights transfer is implied.

## Rebuild on Windows

The static site runs without a build. Re-rendering requires Python 3.12, a working OpenGL 3.3 context, local Segoe UI fonts, network access for the first RCSB downloads and the Kokoro model files. The original render used the Intel Arc GPU with ModernGL. Goo specializes in whole-cell and tissue simulation. This project uses a custom OpenGL renderer to animate individual protein subunits and molecular markers. There is no Blender file.

1. Install the packages in production/requirements.txt in a Python environment. Set KOKORO_DIR to the folder containing kokoro-v1.0.onnx and voices-v1.0.bin. These weights are not needed for playback.
2. Run the following commands from the project root. The final step replaces both video exports. Preserve an earlier master first if needed.

~~~powershell
python -X utf8 production/voice.py
python -X utf8 production/movie.py
python -X utf8 production/movie.py render
python -X utf8 production/package.py
~~~

The first step creates cache/scenes.json under production and writes app/data.js, caption cues and case audio. The second produces sample frames in production/cache. The third renders a silent 1080p movie. The last combines audio, chapters and subtitles, then creates the web video and stills. If editing the script, check hard-coded visual timing in movie.py, review links and descriptions in study.js, and update both text transcripts. Clear or rename cached utterances if changing the voice model or speed.

For local HTTP preview run `python production/preview.py` and visit [the local site](http://127.0.0.1:4481/). Only app is served.

## Verification

- FFmpeg decoded both video and audio streams completely in each MP4 with exit code zero. Confirmed resolution, frame count, duration, embedded master subtitles and chapters. Inspected representative renders, sampled the narration, and checked the 34 WebVTT cues load.
- Chrome via Playwright passed play/pause, eight chapter seeks, speed, transcript seeking, caption activation, still-frame listening, five structure selections, all three experiment recordings, practice feedback, full score, reset, shortcut disabling, Alt+A, preference persistence, reset and OS reduced motion. Direct file playback and its 30 caption cues also passed. No page exceptions or HTTP errors were observed during the final run.
- Checked document width at 320, 390, 768, 1024 and 1440 CSS pixels, plus 320, 390, 768 and 1440 at 200% preference size with extended spacing and high contrast. No horizontal document overflow was detected.
- Remaining reviews include faculty accuracy and terminology, complete human caption and pronunciation review, assistive technology, physical devices and other browsers. Accessibility is a design target. No accessibility certification is claimed.

## SHA-256

~~~text
7AB8C7C5A141CF6395185DD6A06B64B94EF3A9B3A19344D82C644EF942C0FBDA  Video/Cellular Respiration.mp4
4E80731100819898AF3B25C14F999F1FDB75056DAC906C999651D31F196A63E6  app/media/respiration.mp4
~~~

## Low-data playback build

- Default 720p: `app/media/respiration-low-data.mp4` (19232612 bytes, SHA-256 `915910c24f84dd401186ac8f6161f28397be493e3fbb82f421ac389e334d4bdb`). Original preserved as a download.
- Still frames + audio: `app/media/respiration-narration.m4a` (1139043 bytes, SHA-256 `bd3c35e3035de3be359ac9cee2acbfe44fc765adae7162a9ba4ff5cc81b7a68a`).
- Caption file, frame cadence and chapter timing unchanged. Regenerate with `python production/low-data.py` after packaging.

## Student-facing written readings

- [OpenStax 24.2 Carbohydrate Metabolism](https://openstax.org/books/anatomy-and-physiology-2e/pages/24-2-carbohydrate-metabolism)
