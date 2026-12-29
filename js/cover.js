const MAT = /^#[0-9a-f]{6}$/i;
const DEFAULT_MAT = "#000000";

const SLIDE_MS = 7000;
const LABEL_FADE_MS = 450;

export function parseSlides(list) {
  if (!Array.isArray(list)) throw new Error("The file must hold a list of slides.");
  if (!list.length) throw new Error("The file has no slides.");
  return list.map((slide, i) => {
    for (const field of ["photo", "location"]) {
      if (typeof slide?.[field] !== "string" || !slide[field].trim()) throw new Error(`Slide ${i + 1} needs text in "${field}".`);
    }
    const {photo, location, mat = DEFAULT_MAT} = slide;
    if (!MAT.test(mat)) throw new Error(`Slide ${i + 1} has the mat "${mat}". Use a color like "#2e201d".`);
    return {photo, location, mat};
  });
}

export async function loadSlides(url) {
  const res = await fetch(url, {cache: "no-cache"});
  if (!res.ok) throw new Error(`HTTP ${res.status}.`);
  return parseSlides(await res.json());
}

export function initCover({cover, slides, photosUrl}) {
  const track = cover.querySelector(".track");
  const label = cover.querySelector(".loc");
  const dotBox = cover.querySelector(".dots");
  const arrows = cover.querySelectorAll(".arr");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const frames = slides.map(({photo, mat}) => {
    const img = document.createElement("img");
    img.src = photosUrl + encodeURIComponent(photo);
    img.alt = "";
    img.decoding = "async";
    const frame = document.createElement("div");
    frame.className = "slide";
    frame.style.background = mat;
    frame.replaceChildren(img);
    return frame;
  });
  track.replaceChildren(...frames);
  label.textContent = slides[0].location;
  label.hidden = false;
  if (slides.length < 2) return;

  const dots = slides.map(({location}, i) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.setAttribute("aria-label", `Show photo ${i + 1} of ${slides.length}: ${location}`);
    dot.addEventListener("click", () => {
      go(i);
      restart();
    });
    return dot;
  });
  dotBox.replaceChildren(...dots);
  dotBox.hidden = false;
  for (const arrow of arrows) arrow.hidden = false;

  let index = 0;
  let labelTimer;
  let autoplay;
  const go = (next, fade = true) => {
    index = (next + slides.length) % slides.length;
    dots.forEach((dot, i) => {
      dot.classList.toggle("on", i === index);
      if (i === index) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
    track.style.transform = `translateX(${-100 * index}%)`;
    clearTimeout(labelTimer);
    if (!fade) return;
    if (reduced.matches) {
      label.textContent = slides[index].location;
      label.style.opacity = 1;
      return;
    }
    label.style.opacity = 0;
    labelTimer = setTimeout(() => {
      label.textContent = slides[index].location;
      label.style.opacity = 1;
    }, LABEL_FADE_MS);
  };
  const restart = () => {
    clearInterval(autoplay);
    autoplay = setInterval(() => go(index + 1), SLIDE_MS);
  };
  cover.querySelector(".arr.l").addEventListener("click", () => {
    go(index - 1);
    restart();
  });
  cover.querySelector(".arr.r").addEventListener("click", () => {
    go(index + 1);
    restart();
  });
  go(0, false);
  restart();
}
