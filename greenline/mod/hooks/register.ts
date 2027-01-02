import type { EngineInterface, Register } from 'claude-code'

import { API, ICON, detail, dueAlerts, loadBoards, loadLayout, placeNear, statusLine } from './mbta'
import type { Alert, Board, Fetch, Layout, Point } from './mbta'

// Where Homebrew puts `brew install --cask corelocationcli`, should PATH not have it.
const LOCATORS = ['CoreLocationCLI', '/opt/homebrew/bin/CoreLocationCLI', '/usr/local/bin/CoreLocationCLI']
const LOCATE_MS = 5 * 60_000
// After a 429, how long to leave the MBTA alone: its limit is counted per minute.
const BACKOFF_MS = 60_000


type State = {
  configuredKey: string
  /** The key in use, looked up once: '' when there is none. */
  key?: string
  /** No requests before this time: set when the MBTA says we are rate limited. */
  quietUntil?: number
  /** The refresh under way, which a second caller waits on rather than starting its own. */
  refreshing?: Promise<void>
  /** The `alerts` option: off, nothing is announced and the status line carries on alone. */
  alerts: boolean
  alertMinutes: number
  desktopNotify: boolean
  /** The `place` option: one of the watches' places, `all`, or `auto` to go by this Mac's location. */
  only: string
  /** The place this Mac was last found at; undefined until a location comes back. */
  place?: string
  locatedAt?: number
  /** Prediction ids already announced, so each train or bus alerts once. */
  alerted: Set<string>
  layout?: Layout
  boards: Board[]
  error?: string
}

/** This Mac's location from CoreLocationCLI; undefined when it isn't installed or isn't allowed to say. */
async function locate($: EngineInterface): Promise<Point | undefined> {
  for (const locator of LOCATORS) {
    try {
      const { exitCode, stdout } = await $.process.run([locator, '--format', '%latitude %longitude'], { timeoutMs: 10_000 })
      const parts = stdout.trim().split(/\s+/)
      const [latitude, longitude] = parts.map(Number)
      if (exitCode !== 0 || parts.length !== 2 || !Number.isFinite(latitude) || !Number.isFinite(longitude)) return undefined
      return { latitude: latitude!, longitude: longitude! }
    } catch {
      // not at this path
    }
  }
  return undefined
}

/** The place to show: the configured one, else wherever this Mac is, else undefined for every stop. */
async function placeNow($: EngineInterface, state: State, layout: Layout): Promise<string | undefined> {
  if (state.only !== 'auto') return state.only === 'all' ? undefined : state.only
  const now = await $.clock.now()
  if (state.locatedAt === undefined || now - state.locatedAt >= LOCATE_MS) {
    state.locatedAt = now
    const here = await locate($)
    // a lookup that fails keeps the last place rather than bringing every stop back
    if (here) state.place = placeNear(here, layout)
  }
  return state.place
}

/**
 * The MBTA key: the configured one, else MBTA_API_KEY from the environment,
 * else from the login shell. A session the desktop app starts doesn't get
 * what ~/.zshrc exports, and without a key every window shares 20 requests a minute.
 */
async function findKey($: EngineInterface, state: State): Promise<string> {
  if (state.configuredKey) return state.configuredKey
  const fromEnv = ((await $.env.get('MBTA_API_KEY')) ?? '').trim()
  if (fromEnv) return fromEnv
  try {
    const shell = (await $.env.get('SHELL')) || '/bin/zsh'
    const { stdout } = await $.process.run([shell, '-ic', 'printf "MBTA_API_KEY=%s\\n" "$MBTA_API_KEY"'], { timeoutMs: 15_000 })
    return /^MBTA_API_KEY=(.*)$/m.exec(stdout)?.[1]?.trim() ?? ''
  } catch {
    return ''
  }
}

function refresh($: EngineInterface, state: State): Promise<void> {
  return (state.refreshing ??= load($, state).finally(() => {
    state.refreshing = undefined
  }))
}

async function load($: EngineInterface, state: State): Promise<void> {
  if (state.quietUntil !== undefined && (await $.clock.now()) < state.quietUntil) return
  const key = (state.key ??= await findKey($, state))
  const headers: Record<string, string> = { accept: 'application/vnd.api+json' }
  if (key) headers['x-api-key'] = key

  const fetch: Fetch = async (path, params) => {
    const query = new URLSearchParams(params).toString()
    const res = await $.http.fetch(`${API}${path}${query ? `?${query}` : ''}`, { headers })
    if (!res.ok) {
      const hint = res.status === 403 ? ' (check api_key)' : res.status === 429 ? ' (rate limited)' : ''
      if (res.status === 429) state.quietUntil = (await $.clock.now()) + BACKOFF_MS
      throw new Error(`MBTA API ${res.status}${hint}`)
    }
    return JSON.parse(res.text)
  }

  try {
    state.layout ??= await loadLayout(fetch)
    const place = await placeNow($, state, state.layout)
    state.boards = await loadBoards(fetch, state.layout, await $.clock.now(), place)
    state.error = undefined
    $.ui.status(statusLine(state.boards))
    if (state.alerts) {
      for (const alert of dueAlerts(state.boards, state.alertMinutes, state.alerted)) {
        await announce($, state, alert)
      }
    }
  } catch (err) {
    state.error = err instanceof Error ? err.message : String(err)
    $.ui.status(`🚋 MBTA: ${state.error}`)
  }
}

async function announce($: EngineInterface, state: State, alert: Alert): Promise<void> {
  $.ui.toast(`${ICON[alert.vehicle]} ${alert.text}`, { timeoutMs: 20000 })
  if (!state.desktopNotify) return
  // macOS notification, so it reaches you outside the terminal; elsewhere this just fails quietly
  const quoted = (text: string) => `"${text.replace(/["\\]/g, '')}"`
  try {
    await $.process.run([
      'osascript',
      '-e',
      `display notification ${quoted(alert.text)} with title "MBTA" sound name "Glass"`,
    ])
  } catch {
    // no osascript here
  }
}

/** Under the /greenline answer: why these stops are the ones shown. */
function footnote(state: State): string {
  if (state.only !== 'auto') return ''
  if (state.place !== undefined) return `\n\nShowing ${state.place} only: it's the stop nearest this Mac.`
  return (
    "\n\nShowing every stop: this Mac's location isn't available. " +
    'Allow CoreLocationCLI under System Settings → Privacy & Security → Location Services ' +
    '(brew install --cask corelocationcli if it is missing).'
  )
}

export const register: Register = (on, options) => {
  const state: State = {
    configuredKey: typeof options.api_key === 'string' ? options.api_key.trim() : '',
    alerts: options.alerts !== false,
    alertMinutes: Number(options.alert_minutes) || 5,
    desktopNotify: options.desktop_notify !== false,
    only: typeof options.place === 'string' ? options.place : 'auto',
    alerted: new Set(),
    boards: [],
  }
  const refreshMs = Math.max(15, Number(options.refresh_seconds) || 30) * 1000

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'greenline',
      description: "Next Green Line C trains at Washington Square and St. Mary's Street, and the 66 and 86 buses at Harvard's SEC",
    })
    void refresh($, state)
    $.clock.every(refreshMs, () => refresh($, state))
    return next(e)
  })

  on('command.run', { command: 'greenline' }, async $ => {
    await refresh($, state)
    if (state.error) return { text: `MBTA: ${state.error}` }
    return { text: `${detail(state.boards)}${footnote(state)}` }
  })
}
