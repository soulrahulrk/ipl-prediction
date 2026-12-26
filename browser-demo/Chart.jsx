import { useRef } from 'react';
export function Chart({ values, index, onSelect, format = (x) => x.toFixed(2), target }) {
  const ref = useRef(null);
  const max = Math.max(...values, target ?? -Infinity),
    min = Math.min(...values, target ?? Infinity);
  const margin = (max - min) * 0.12 || 1;
  const hi = max + margin,
    lo = Math.max(min - margin, 0);
  const x = (i) => (i / (values.length - 1)) * 1000;
  const y = (n) => 250 - (250 * (n - lo)) / (hi - lo);
  const pts = values.map((v, i) => x(i) + ',' + y(v)).join(' ');
  const pick = (e) => {
    const r = ref.current.getBoundingClientRect();
    onSelect(
      Math.max(
        0,
        Math.min(
          values.length - 1,
          Math.round(((e.clientX - r.left) / r.width) * (values.length - 1))
        )
      )
    );
  };
  return (
    <div className="plot">
      <div className="axis">
        {Array.from({ length: 5 }, (_, i) => (
          <span key={i}>{format(hi - ((hi - lo) * i) / 4)}</span>
        ))}
      </div>
      <div
        className="graph"
        ref={ref}
        onPointerDown={pick}
        onPointerMove={(e) => {
          if (e.pointerType === 'mouse' || e.buttons) pick(e);
        }}
      >
        <svg viewBox="0 0 1000 250" preserveAspectRatio="none" aria-hidden="true">
          <defs>
            <linearGradient id="wash" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="currentColor" stopOpacity=".44" />
              <stop offset="1" stopColor="currentColor" stopOpacity=".02" />
            </linearGradient>
          </defs>
          {[0, 1, 2, 3, 4].map((i) => (
            <path
              key={i}
              d={'M0 ' + 62.5 * i + 'h1000'}
              stroke="var(--line)"
              strokeDasharray="4 4"
            />
          ))}
          {target != null && (
            <path
              d={'M0 ' + y(target) + 'h1000'}
              stroke="var(--muted)"
              strokeWidth="1.5"
              strokeDasharray="8 7"
            />
          )}
          <polygon points={'0,250 ' + pts + ' 1000,250'} fill="url(#wash)" />
          <polyline
            points={pts}
            fill="none"
            stroke="currentColor"
            strokeWidth="2.7"
            strokeLinejoin="round"
            vectorEffect="non-scaling-stroke"
          />
        </svg>
        <div className="hair" style={{ left: x(index) / 10 + '%' }}>
          <span style={{ top: y(values[index]) * 0.4 + '%' }} />
        </div>
        <div className="ticks">
          {Array.from({ length: 6 }, (_, j) => (
            <span key={j}>{1 + Math.round((j * (values.length - 1)) / 5)}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
