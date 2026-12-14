"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("respiration-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const ch of chapters)
    for (const [start, end, text] of ch.lines)
      local.addCue(new VTTCue(start, end + 0.14, text));
}
const slides = [
  "cover",
  "carbon",
  "folds",
  "oxidation",
  "cycle",
  "pump",
  "rotor",
  "yield",
];
const descriptions = [
  "A cutaway mitochondrion floats among fibers. Its inner membrane folds deeply into the organelle.",
  "Six gold carbon markers separate into two groups of three. Two ATP are invested and four are produced, leaving two net ATP and two NADH.",
  "Two groups of three carbons move into the cutaway. The inner membrane forms cristae around the fluid matrix.",
  "Two three-carbon groups each release one carbon dioxide. The two remaining carbon pairs acquire coenzyme A.",
  "A two-carbon group joins a four-carbon acceptor. Six carbon markers circle an enzyme, two leave as carbon dioxide, and four remain.",
  "Turquoise points move across the proteins from left to right. Amber protons rise through the pumps. At right, oxygen is reduced to water.",
  "Amber protons descend through the inner membrane. A rotor turns above the catalytic head in the matrix, where ATP is released.",
  "A mitochondrion appears beside the typical total yield of 30 to 32 ATP per glucose.",
];
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>0" +
      (i + 1) +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) => (b.onclick = () => jump(chapters[i].start + 0.46, !player.paused)),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = "0" + (n + 1) + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || descriptions[n];
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.defaultPlaybackRate = player.playbackRate;
  next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  mediaStatus("");
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
function mediaStatus(message) {
  const status = $("media-status");
  status.hidden = !message;
  status.textContent = message;
}
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  let bufferNotice;
  const clearBufferNotice = () => {
    clearTimeout(bufferNotice);
    if (el === player) mediaStatus("");
  };
  el.addEventListener("waiting", () => {
    clearTimeout(bufferNotice);
    if (el !== player || el.paused) return;
    bufferNotice = setTimeout(() => {
      if (el === player && !el.paused && el.readyState < 3) {
        mediaStatus(el === video
          ? "Buffering. Try Still frames + audio or download the video."
          : "Buffering audio. You can download the audio or open the transcript.");
      }
    }, 1200);
  });
  for (const event of ["playing", "pause", "ended", "emptied"]) {
    el.addEventListener(event, clearBufferNotice);
  }
  el.addEventListener("error", () => {
    clearTimeout(bufferNotice);
    if (el === player) mediaStatus("Media could not load. Try a download or the transcript.");
  });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem("respiration-keys", shortcuts ? "on" : "off");
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || 154,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});
const features = [
  [
    "Outer membrane",
    2,
    36,
    29,
    "The outer boundary separates the mitochondrion from the cytosol. Pyruvate passes through outer membrane pores before crossing the inner membrane on a carrier.",
  ],
  [
    "Cristae",
    2,
    65,
    51,
    "Folds of the inner membrane increase the surface available for electron transport and ATP synthesis.",
  ],
  [
    "Matrix",
    2,
    31,
    46,
    "This fluid surrounds the enzymes that convert pyruvate to acetyl CoA and carry out most steps of the citric acid cycle.",
  ],
  [
    "Proton pumps",
    5,
    53,
    49,
    "Complexes I, III and IV move protons from the matrix into the intermembrane space as electrons pass down the chain. The ring marks complex III.",
  ],
  [
    "ATP synthase",
    6,
    51,
    63,
    "Protons flow back through the membrane sector. The rotor drives changes in the head facing the matrix, where ATP forms from ADP and phosphate.",
  ],
];
function selectFeature(i) {
  const [name, n, x, y, body] = features[i];
  $("anatomy").src = "media/" + slides[n] + ".jpg";
  $("anatomy").alt =
    descriptions[n] + " The ring marks " + name.toLowerCase() + ".";
  $("pin").style.left = x + "%";
  $("pin").style.top = y + "%";
  $("structureText").innerHTML =
    "<h3>" + name + "</h3><p>" + body + "</p><button>Review the scene</button>";
  $("structureText").querySelector("button").onclick = () =>
    jump([41, 43, 47, 102, 119][i], true, true);
  [...$("structures").children].forEach((b, j) => press(b, i === j));
}
features.forEach(([name], i) => {
  const b = document.createElement("button");
  b.textContent = name;
  b.onclick = () => {
    player.pause();
    selectFeature(i);
  };
  $("structures").append(b);
});
selectFeature(1);
document.querySelectorAll("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      player.pause();
      experiment.pause();
      document.querySelectorAll("[data-view]").forEach((a) => {
        press(a, a === b);
        $(a.dataset.view).hidden = a !== b;
      });
    }),
);
function condition() {
  player.pause();
  experiment.pause();
  const i = $("condition").selectedIndex;
  $("changed").textContent = $("condition").options[i].text;
  $("normal").textContent = [
    "Oxygen accepts electrons at complex IV, allowing the chain to keep pumping protons.",
    "The inner membrane limits proton movement, so the gradient can drive ATP synthase.",
    "Protons return through ATP synthase, turning the rotor and supporting ATP production.",
  ][i];
  $("result").textContent = cases[i];
  experiment.defaultPlaybackRate = player.playbackRate;
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate = player.playbackRate;
  document.querySelector(".review").onclick = () =>
    jump([105.4, 100.5, 115.6][i], true, true);
}
$("condition").onchange = condition;
condition();
const quiz = [
  [
    "Where does glycolysis take place?",
    ["Mitochondrial matrix", "Cytosol", "Intermembrane space"],
    1,
    "Glycolysis splits glucose in the cytosol before pyruvate enters the mitochondrion.",
    14.5,
  ],
  [
    "How many carbons remain in the two acetyl groups together?",
    ["Two", "Three", "Four"],
    2,
    "Each pyruvate loses one of its three carbons as carbon dioxide, leaving two carbons in each acetyl group.",
    50.5,
  ],
  [
    "Which molecule is regenerated during each turn of the citric acid cycle?",
    ["Oxaloacetate", "Glucose", "Pyruvate"],
    0,
    "The four-carbon acceptor oxaloacetate is available to combine with another acetyl group.",
    74.3,
  ],
  [
    "What happens to oxygen at the end of electron transport?",
    [
      "It becomes carbon dioxide.",
      "It accepts electrons and forms water.",
      "It carries protons through ATP synthase.",
    ],
    1,
    "At complex IV, oxygen accepts electrons and combines with protons to form water.",
    105.4,
  ],
  [
    "Which direction of proton flow normally drives ATP synthase?",
    [
      "From the matrix to the cytosol",
      "From the matrix to the intermembrane space",
      "From the intermembrane space to the matrix",
    ],
    2,
    "Protons return down their electrochemical gradient through ATP synthase. The resulting rotation supports ATP formation.",
    115.6,
  ],
];
let index = 0,
  score = 0,
  marked = false;
function ask(focus) {
  marked = false;
  $("feedback").textContent = "";
  $("revisit").hidden = true;
  $("submit").hidden = false;
  $("submit").textContent = "Check answer";
  const [q, options] = quiz[index];
  $("practice").innerHTML =
    "<fieldset><legend>" +
    (index + 1) +
    " of 5 · " +
    q +
    "</legend>" +
    options
      .map(
        (s, i) =>
          '<label><input type="radio" name="option" value="' +
          i +
          '">' +
          s +
          "</label>",
      )
      .join("") +
    "</fieldset>";
  if (focus) $("practice").querySelector("input").focus();
}
$("reset").onclick = () => {
  index = score = 0;
  ask(true);
};
$("submit").onclick = () => {
  if (marked) {
    if (++index < quiz.length) return ask(true);
    $("submit").hidden = $("revisit").hidden = true;
    $("practice").textContent = "";
    $("feedback").textContent = "You answered " + score + " of 5 correctly.";
    $("reset").focus();
    return;
  }
  const answer = $("practice").querySelector("input:checked");
  if (!answer) {
    $("feedback").textContent = "Choose one answer first.";
    return;
  }
  const correct = +answer.value === quiz[index][2];
  if (correct) score++;
  $("feedback").textContent =
    (correct ? "Correct. " : "Review this idea. ") + quiz[index][3];
  $("practice").querySelector("fieldset").disabled = true;
  marked = true;
  $("revisit").hidden = false;
  $("revisit").onclick = () => jump(quiz[index][4], true, true);
  $("submit").textContent = index === 4 ? "See score" : "Next question";
};
ask(false);
