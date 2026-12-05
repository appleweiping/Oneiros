import { fmtNum, isNum } from '../format.js'

const W = 132
const H = 18
const PAD = 6

/**
 * Inline interval plot in the directed space of a prediction: zero, the registered minimum
 * effect (dashed), the CI as a segment and the point estimate as a dot.
 */
export default function CiBar({ ci, estimate, minEffect, verdict }) {
  if (!Array.isArray(ci) || !isNum(ci[0]) || !isNum(ci[1])) return null
  const [lo, hi] = ci
  const values = [0, lo, hi, isNum(minEffect) ? minEffect : 0, isNum(estimate) ? estimate : 0]
  let min = Math.min(...values)
  let max = Math.max(...values)
  const span = max - min || 1
  min -= span * 0.08
  max += span * 0.08
  const x = (v) => PAD + ((v - min) / (max - min)) * (W - 2 * PAD)
  const mid = H / 2
  const text = `CI [${fmtNum(lo)}, ${fmtNum(hi)}], estimate ${fmtNum(estimate)}, zero and minimum effect ${fmtNum(minEffect)} marked`
  return (
    <svg className={`ci-bar ci-${verdict ?? 'none'}`} width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={text}>
      <title>{text}</title>
      <line className="ci-axis" x1={PAD} x2={W - PAD} y1={mid} y2={mid} />
      <line className="ci-zero" x1={x(0)} x2={x(0)} y1={2} y2={H - 2} />
      {isNum(minEffect) && <line className="ci-min" x1={x(minEffect)} x2={x(minEffect)} y1={1} y2={H - 1} />}
      <line className="ci-seg" x1={x(lo)} x2={x(hi)} y1={mid} y2={mid} />
      <line className="ci-cap" x1={x(lo)} x2={x(lo)} y1={mid - 4} y2={mid + 4} />
      <line className="ci-cap" x1={x(hi)} x2={x(hi)} y1={mid - 4} y2={mid + 4} />
      {isNum(estimate) && <circle className="ci-dot" cx={x(estimate)} cy={mid} r={2.6} />}
    </svg>
  )
}
