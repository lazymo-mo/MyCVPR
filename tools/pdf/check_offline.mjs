// The unmodified PDF is the reference with CMaps enabled. The upload candidate
// must render identically without a CMap URL, a network request or system fonts.
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { createCanvas } from "@napi-rs/canvas";
import { getDocument } from "pdfjs-dist/legacy/build/pdf.mjs";

const [original, candidate] = process.argv.slice(2);
if (!original || !candidate) {
  throw new Error("Usage: node check_offline.mjs ORIGINAL.pdf CANDIDATE.pdf");
}
const pdfjs = import.meta.resolve("pdfjs-dist/legacy/build/pdf.mjs");
const cmaps = fileURLToPath(new URL("../../cmaps/", pdfjs)).replaceAll("\\", "/");

async function openPDF(file, withMaps) {
  return getDocument({
    data: new Uint8Array(await readFile(file)),
    useSystemFonts: false,
    disableFontFace: true,
    isEvalSupported: false,
    useWorkerFetch: false,
    verbosity: 0,
    ...(withMaps ? { cMapUrl: cmaps, cMapPacked: true } : {}),
  });
}

async function render(doc, number) {
  const page = await doc.getPage(number);
  const viewport = page.getViewport({ scale: 1.5 });
  const canvas = createCanvas(Math.ceil(viewport.width), Math.ceil(viewport.height));
  try {
    await page.render({ canvas, viewport }).promise;
    const text = (await page.getTextContent()).items.map(item => item.str ?? "").join("");
    const pixels = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height).data;
    return { text, pixels: Buffer.from(pixels.buffer, pixels.byteOffset, pixels.byteLength) };
  } finally {
    page.cleanup();
    canvas.width = canvas.height = 0;
  }
}

const tasks = await Promise.all([openPDF(original, true), openPDF(candidate, false)]);
try {
  const [reference, offline] = await Promise.all(tasks.map(task => task.promise));
  if (offline.numPages !== reference.numPages) throw new Error("Page count changed");
  let han = 0;
  for (let n = 1; n <= reference.numPages; n++) {
    const expected = await render(reference, n);
    const actual = await render(offline, n);
    if (expected.text !== actual.text || actual.text.includes("\uFFFD")) {
      throw new Error("Offline PDF text differs or contains a replacement character on page " + n);
    }
    if (!expected.pixels.equals(actual.pixels)) {
      throw new Error("Offline PDF rendering differs on page " + n);
    }
    han += (actual.text.match(/\p{Script=Han}/gu) ?? []).length;
  }
  if (!han) throw new Error("No Chinese text found in the manuscript");
  console.log("Offline PDF.js check passed for %d pages and %d Han characters.", offline.numPages, han);
} finally {
  await Promise.all(tasks.map(task => task.destroy()));
}
