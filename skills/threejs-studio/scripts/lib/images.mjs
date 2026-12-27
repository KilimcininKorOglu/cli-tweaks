import fs from 'node:fs';
import path from 'node:path';
import { UsageError } from './args.mjs';

const TYPES = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };

const toDataUrl = (data, type = 'image/png') => `data:${type};base64,${data.toString('base64')}`;

/** Reads the user's reference image. It may lie outside the project, because only this tool opens it. */
export function readReference(file) {
  const type = TYPES[path.extname(file).toLowerCase()];
  if (!type || !fs.existsSync(file)) throw new UsageError(`the reference must be an existing PNG, JPEG or WebP file: ${file}`);
  return { label: 'reference', url: toDataUrl(fs.readFileSync(file), type) };
}

export const asPicture = (label, data) => ({ label, url: toDataUrl(data) });

/** Places pictures side by side on one sheet, so that a single look compares them. */
export async function buildSheet(browser, pictures, size) {
  const columns = Math.min(pictures.length, pictures.length > 4 ? 3 : 2);
  const width = 720;
  const context = await browser.newContext({ viewport: { width: columns * width, height: 400 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await page.evaluate(async ({ pictures, columns, width, ratio }) => {
    document.body.style.cssText = `margin:0;display:grid;grid-template-columns:repeat(${columns},${width}px);background:#111;color:#eee;font:16px sans-serif`;
    for (const { label, url } of pictures) {
      const image = Object.assign(new Image(), { src: url });
      image.style.cssText = `display:block;width:${width}px;aspect-ratio:${ratio};object-fit:contain`;
      const figure = document.createElement('figure');
      figure.style.margin = 0;
      const caption = Object.assign(document.createElement('figcaption'), { textContent: label });
      caption.style.padding = '6px 10px';
      figure.append(image, caption);
      document.body.append(figure);
      await image.decode();
    }
  }, { pictures, columns, width, ratio: size.width / size.height });
  const sheet = await page.screenshot({ fullPage: true });
  await context.close();
  return sheet;
}

/** Compares two frames of the same size. Both results are shares of the full color range, 0 to 1. */
export async function compareFrames(browser, first, second) {
  const context = await browser.newContext();
  const page = await context.newPage();
  const result = await page.evaluate(async (urls) => {
    const pixels = await Promise.all(urls.map(async (url) => {
      const image = Object.assign(new Image(), { src: url });
      await image.decode();
      const canvas = new OffscreenCanvas(image.width, image.height).getContext('2d');
      canvas.drawImage(image, 0, 0);
      return canvas.getImageData(0, 0, image.width, image.height).data;
    }));
    let sum = 0;
    let largest = 0;
    for (let i = 0; i < pixels[0].length; i++) {
      const difference = Math.abs(pixels[0][i] - pixels[1][i]);
      sum += difference;
      largest = Math.max(largest, difference);
    }
    return { mean: sum / pixels[0].length / 255, largest: largest / 255 };
  }, [toDataUrl(first), toDataUrl(second)]);
  await context.close();
  return result;
}
