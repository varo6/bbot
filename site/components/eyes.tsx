'use client';
import { useEffect, useRef } from 'react';

/** The eyes of the logo, which look at the pointer. */
export function Eyes({ className }: { className?: string }) {
  const svg = useRef<SVGSVGElement>(null);
  const gaze = useRef<SVGGElement>(null);

  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    function look(e: PointerEvent) {
      const box = svg.current?.getBoundingClientRect();
      if (!box) return;
      const x = e.clientX - (box.left + box.width / 2);
      const y = e.clientY - (box.top + box.height / 2);
      // Full tilt once the pointer is about one eye away.
      const reach = 1 / Math.max(Math.hypot(x, y), box.width / 3);
      gaze.current?.setAttribute('transform', `translate(${x * reach * 14} ${y * reach * 16})`);
    }
    addEventListener('pointermove', look, { passive: true });
    return () => removeEventListener('pointermove', look);
  }, []);

  return (
    <svg ref={svg} viewBox="104 230 190 123" className={className} aria-hidden>
      <g className="eyes-blink">
        <ellipse cx="148" cy="300" rx="42" ry="51" fill="#fff" />
        <ellipse cx="245" cy="290" rx="47" ry="58" fill="#fff" />
        <g ref={gaze} fill="#1c0a10" className="transition-transform duration-150 ease-out">
          <ellipse cx="148" cy="300" rx="25" ry="33" />
          <ellipse cx="245" cy="290" rx="29" ry="37" />
          <circle cx="156" cy="285" r="8" fill="#fff" />
          <circle cx="254" cy="274" r="9" fill="#fff" />
        </g>
      </g>
    </svg>
  );
}
