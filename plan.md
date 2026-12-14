# Cellular respiration production plan

The goal is a narrated 3D journey from glucose to ATP for an introductory human anatomy and physiology class. The MP4 stands alone. A static study app adds self-paced exploration and practice.

## 1. Source review and storyboard • complete

Use Chapter 4 section 4.4 of the supplied outline for sequence and carbon accounting. Check the cytosol, mitochondrial membranes, cristae and muscle context against Cells and Metabolism page 15. Follow the lecture sequence in Hole’s Human Anatomy & Physiology chapter 4, slides 17–29. Create original visuals and wording. Keep source files outside the published tree.

| Start | Scene | Learning objective |
| --- | --- | --- |
| 00:00 | Cellular respiration | Connect glucose oxidation to ATP use in muscle |
| 00:13.924 | Glycolysis | Account for six carbons, two net ATP and two NADH |
| 00:37.090 | Into the mitochondrion | Locate the two membranes, cristae and matrix |
| 00:49.981 | Pyruvate oxidation | Account for two acetyl groups, two CO₂ and two NADH |
| 01:05.817 | Citric acid cycle | Explain citrate formation and regeneration of oxaloacetate |
| 01:28.283 | Electron transport | Follow electrons, proton pumping and reduction of oxygen |
| 01:51.986 | ATP synthase | Connect proton return and rotation to ATP formation |
| 02:10.719 | The energy yield | Relate the typical ATP estimate to muscle work |
| 02:30.881 | Credits | Identify instructor, institution, narration and structures |

## 2. Sound and image • complete

Generate American English narration locally using Kokoro v1 and af_heart, then derive the cue timings from each utterance. Render perspective 3D geometry with depth-dependent focus, ambient occlusion, procedural surface textures and moving proteins. Use RCSB structures for the enzyme models. Keep the carbon bookkeeping legible at lecture viewing distances.

Create the 1080p master in the local Video folder with embedded subtitles, English audio and chapters. Export a VTT and descriptive transcript. Encode a smaller 720p copy for browser playback.

## 3. Study app • complete

Use the [muscle contraction journey](https://dr-garcia-muscle-contraction.netlify.app/) as the interaction reference. Provide chapter selection, speed, native controls, captions, timestamped transcript, still-frame listening, five structures, three narrated comparisons, five explanatory practice questions, preferences, instructor credit and accessibility support. Keep all media local to the site. Prepare a no-build Netlify configuration and commit the app and generator to the requested GitHub repository.

## 4. Validation and release

- Check both video streams to the last frame and inspect representative frames and voice samples.
- Exercise player, chapter links, practice, comparisons, preference persistence and narrow layouts in Chrome. See handoff.md for results.
- Before classroom release, review the ATP convention with faculty, listen through and review captions, and test assistive technology and physical devices. Confirm hosting and seek behavior on Netlify when a deployment is authorized.
