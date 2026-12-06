import { fmtSigned, isNum } from '../format.js'

const WIDTH = 116
const HEIGHT = 20
const PAD = 6

/**
 * Inline vector interval plot in directed gain space:
 * renders 0 reference line, registered min_improvement threshold (dashed),
 * 95% bootstrap confidence interval segment with end caps, and point estimate marker.
 */
export default function CiBar({ ci, estimate, minEffect, verdict }) {
  if (!Array.isArray(ci) || !isNum(ci[0]) || !isNum(ci[1])) {
    return <span className="mono muted">--</span>
  }
  const [lo, hi] = ci
  const pts = [0, lo, hi]
  if (isNum(minEffect)) pts.push(minEffect)
  if (isNum(estimate)) pts.push(estimate)

  let min = Math.min(...pts)
  let max = Math.max(...pts)
  const span = max - min || 0.02
  min -= span * 0.1
  max += span * 0.1

  const x = (v) => PAD + ((v - min) / (max - min)) * (WIDTH - 2 * PAD)
  const mid = HEIGHT / 2
  const label = `95% CI [${fmtSigned(lo)}, ${fmtSigned(hi)}], directed gain ${fmtSigned(estimate)}`

  return (
    <svg
      className={`ci-bar ci-${verdict || 'neutral'}`}
      width={WIDTH}
      height={HEIGHT}
      viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
      role="img"
      aria-label={label}
    >
      <title>{label}</title>
      <line className="ci-axis" x1={PAD} x2={WIDTH - PAD} y1={mid} y2={mid} />
      <line className="ci-zero" x1={x(0)} x2={x(0)} y1={2} y2={HEIGHT - 2} />
      {isNum(minEffect) ? (
        <line className="ci-min" x1={x(minEffect)} x2={x(minEffect)} y1={2} y2={HEIGHT - 2} />
      ) : null}
      <line className="ci-seg" x1={x(lo)} x2={x(hi)} y1={mid} y2={mid} />
      <line className="ci-cap" x1={x(lo)} x2={x(lo)} y1={mid - 4} y2={mid + 4} />
      <line className="ci-cap" x1={x(hi)} x2={x(hi)} y1={mid - 4} y2={mid + 4} />
      {isNum(estimate) ? <circle className="ci-dot" cx={x(estimate)} cy={mid} r={2.6} /> : null}
    </svg>
  )
}
