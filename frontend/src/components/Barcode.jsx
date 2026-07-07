export default function Barcode({ seed = 1, className = '' }) {
  // Deterministic pseudo-random bar widths from a seed, so identical
  // rules always render the same barcode (purely decorative, not scannable).
  const bars = []
  let x = seed
  for (let i = 0; i < 34; i++) {
    x = (x * 9301 + 49297) % 233280
    const width = 1 + Math.floor((x / 233280) * 3)
    bars.push(width)
  }

  return (
    <div className={`barcode ${className}`} aria-hidden="true">
      {bars.map((w, i) => (
        <span key={i} style={{ width: `${w}px` }} />
      ))}
    </div>
  )
}
