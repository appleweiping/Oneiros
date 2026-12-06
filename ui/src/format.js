// Pure formatting utilities for Oneiros Studio (tabular metrics, digests, timestamps, stage ratios).

export const WORKFLOW_STAGE_KEYS = [
  ['w1_discovery', 'W1 Discovery'],
  ['w2_experiments', 'W2 Experiments'],
  ['w3_review', 'W3 Review'],
  ['w4_manuscript', 'W4 Manuscript'],
  ['assurance', '4-Layer Assurance'],
  ['w5_rebuttal', 'W5 Rebuttal'],
  ['w6_resubmit', 'W6 Resubmit'],
  ['w7_talk', 'W7 Talk'],
]

export function isNum(val) {
  return typeof val === 'number' && Number.isFinite(val)
}

export function fmtNum(val, digits = 4) {
  if (!isNum(val)) return '--'
  return val.toFixed(digits)
}

export function fmtSigned(val, digits = 4) {
  if (!isNum(val)) return '--'
  const prefix = val >= 0 ? '+' : ''
  return `${prefix}${val.toFixed(digits)}`
}

export function fmtP(val) {
  if (!isNum(val)) return '--'
  if (val === 0) return '< 1e-12'
  if (val < 0.0001) return val.toExponential(2)
  if (val < 0.01) return val.toFixed(6)
  return val.toFixed(4)
}

export function fmtScore(val) {
  if (!isNum(val)) return '--'
  return val.toFixed(2)
}

export function shortDigest(digest, bodyChars = 16) {
  if (!digest || typeof digest !== 'string') return '--'
  if (digest.startsWith('sha256:')) {
    const hex = digest.slice(7)
    if (hex.length <= bodyChars) return digest
    return `sha256:${hex.slice(0, bodyChars)}...`
  }
  if (digest.length <= bodyChars + 4) return digest
  return `${digest.slice(0, bodyChars)}...`
}

export function fmtUtc(iso) {
  if (!iso || typeof iso !== 'string') return '--'
  return iso.replace('T', ' ').replace('Z', ' UTC')
}

export function fmtShortUtc(iso) {
  if (!iso || typeof iso !== 'string') return '--'
  return iso.replace('T', ' ').slice(0, 16)
}

export function stageRatio(stages) {
  const total = WORKFLOW_STAGE_KEYS.length
  if (!stages || typeof stages !== 'object') {
    return { done: 0, total, text: `0 / ${total} stages` }
  }
  let done = 0
  for (const [key] of WORKFLOW_STAGE_KEYS) {
    if (stages[key]) done += 1
  }
  return { done, total, text: `${done} / ${total} stages` }
}

export function rubricLabel(raw) {
  if (!raw) return ''
  return String(raw).replace(/_/g, ' ')
}

export function toneForWord(word) {
  const w = String(word || '').toLowerCase()
  if (
    [
      'passed',
      'ok',
      'selected',
      'converged',
      'supported',
      'completed',
      'ready',
      'succeeded',
      'survive',
      'accept',
      'weak_accept',
      'accepted',
      'intact',
      'true',
      'connected',
      'enforced',
    ].includes(w)
  ) {
    return 'pos'
  }
  if (
    [
      'failed',
      'fail',
      'killed',
      'refuted',
      'reject',
      'rejected',
      'error',
      'compromised',
      'violation',
    ].includes(w)
  ) {
    return 'neg'
  }
  if (
    [
      'warn',
      'missing_key',
      'borderline',
      'blocked_wiki',
      'pilot_pruned',
      'duplicate',
      'narrowed',
      'inconclusive',
      'reconnecting',
      'attention_required',
    ].includes(w)
  ) {
    return 'warn'
  }
  return 'muted'
}
