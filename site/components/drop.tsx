'use client';
import { useEffect, useRef } from 'react';

// The drop of social.png. public/drop.png is that drawing, one pixel for each of its cells, with
// the eyes looking ahead; here only the pupils and the interference are drawn again.
const W = 144;
const H = 122;
const CREAM = '#fff5ec';
const INK = '#0a0a0a';
const TRAIL = 22;

type Slip = { y: number; h: number; by: number };

/** The bands of social.png, which are also what stays when nothing moves. */
const REST: Slip[] = [
  { y: 28, h: 3, by: 7 },
  { y: 31, h: 2, by: -4 },
  { y: 97, h: 1, by: 3 },
  { y: 98, h: 3, by: 8 },
  { y: 101, h: 1, by: 3 },
];

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

/** Cells of an ellipse given in the coordinates of the logo. */
function ellipse(c: CanvasRenderingContext2D, color: string, cx: number, cy: number, rx: number, ry: number) {
  const S = 0.312;
  const x0 = (cx - 196) * S + 68;
  const y0 = (cy - 251) * S + 61;
  c.fillStyle = color;
  for (let y = Math.ceil(y0 - ry * S); y <= y0 + ry * S; y++) {
    const half = rx * S * Math.sqrt(1 - ((y - y0) / (ry * S)) ** 2);
    const from = Math.ceil(x0 - half);
    c.fillRect(from, y, Math.floor(x0 + half) - from + 1, 1);
  }
}

function eyes(c: CanvasRenderingContext2D, gx: number, gy: number) {
  ellipse(c, CREAM, 148, 300, 42, 51);
  ellipse(c, CREAM, 245, 290, 47, 58);
  ellipse(c, INK, 150 + gx, 299 + gy, 25, 33);
  ellipse(c, INK, 247 + gx, 289 + gy, 29, 37);
  ellipse(c, CREAM, 158 + gx, 284 + gy, 9, 9);
  ellipse(c, CREAM, 256 + gx, 273 + gy, 10, 10);
}

/** Moves some bands sideways, each with a thin trail behind, as a worn tape does. */
function slip(c: CanvasRenderingContext2D, from: HTMLCanvasElement, bands: Slip[]) {
  const data = from.getContext('2d')!.getImageData(0, 0, W, H).data;
  c.clearRect(0, 0, W, H);
  c.drawImage(from, 0, 0);
  for (const { y: top, h, by } of bands) {
    c.clearRect(0, top, W, h);
    c.drawImage(from, 0, top, W, h, by, top, W, h);
    for (let y = top; y < top + h; y++) {
      let lo = -1;
      let hi = -1;
      for (let x = 0; x < W; x++) {
        if (!data[(y * W + x) * 4 + 3]) continue;
        if (lo < 0) lo = x;
        hi = x;
      }
      if (lo < 0) continue;
      for (let q = 1; q < TRAIL; q++) {
        const x = by > 0 ? hi + by + q : lo + by - q;
        if ((1 - q / TRAIL) * 0.7 <= (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16) continue;
        c.fillStyle = q < TRAIL / 3 ? '#dc1f3a' : '#a8162c';
        c.fillRect(x, y, 1, 1);
      }
    }
  }
}

function anyBands(): Slip[] {
  return Array.from({ length: 4 }, () => ({
    y: 8 + Math.floor(Math.random() * 104),
    h: 1 + Math.floor(Math.random() * 4),
    by: (Math.random() < 0.5 ? -1 : 1) * (3 + Math.floor(Math.random() * 9)),
  }));
}

/** The drop, which looks at the pointer and now and then loses its picture for a moment. */
export function Drop({ className }: { className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    const c = canvas?.getContext('2d');
    if (!canvas || !c) return;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const flat = Object.assign(document.createElement('canvas'), { width: W, height: H });
    const f = flat.getContext('2d', { willReadFrequently: true })!;
    const body = new Image();
    let gaze = [4, 0];
    let bands = REST;
    let frame = 0;
    let timer: ReturnType<typeof setTimeout>;

    function draw() {
      frame = 0;
      f.clearRect(0, 0, W, H);
      f.drawImage(body, 0, 0);
      eyes(f, gaze[0], gaze[1]);
      slip(c!, flat, bands);
    }
    function later() {
      frame ||= requestAnimationFrame(draw);
    }
    function look(e: PointerEvent) {
      const box = canvas!.getBoundingClientRect();
      const x = e.clientX - (box.left + box.width / 2);
      const y = e.clientY - (box.top + box.height * 0.62);
      // Full tilt once the pointer is about one eye away.
      const reach = 1 / Math.max(Math.hypot(x, y), box.width / 5);
      gaze = [x * reach * 13, y * reach * 14];
      later();
    }
    function glitch(left: number) {
      bands = left ? anyBands() : REST;
      later();
      timer = setTimeout(() => glitch(left ? left - 1 : 4), left ? 70 : 4000 + Math.random() * 4000);
    }

    body.onload = () => {
      draw();
      if (still) return;
      addEventListener('pointermove', look, { passive: true });
      timer = setTimeout(() => glitch(4), 2500);
    };
    body.src = '/drop.png';
    return () => {
      body.onload = null;
      clearTimeout(timer);
      cancelAnimationFrame(frame);
      removeEventListener('pointermove', look);
    };
  }, []);

  return <canvas ref={ref} width={W} height={H} className={className} style={{ imageRendering: 'pixelated' }} aria-hidden />;
}
