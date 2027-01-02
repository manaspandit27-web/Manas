import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code'

const NOW = Date.parse('2026-10-05T08:00:00-04:00')
const at = (minutes: number) => new Date(NOW + minutes * 60000).toISOString()

// Simplified stop lists, each in travel order for its direction.
const EAST = ['place-clmnl', 'place-tapst', 'place-bcnwa', 'place-cool', 'place-smary', 'place-kencl', 'place-gover']
const WEST = [...EAST].reverse()

// Where the watched stops are, and a spot near each.
const AT: Record<string, { latitude: number; longitude: number }> = {
  'place-bcnwa': { latitude: 42.3394, longitude: -71.1352 },
  'place-smary': { latitude: 42.3459, longitude: -71.1071 },
  '2553': { latitude: 42.3646, longitude: -71.1245 },
}
const NEAR_WASH_SQ = '42.3402 -71.1330'
const NEAR_ST_MARYS = '42.3452 -71.1090'
const AT_SEC = '42.3633 -71.1262'

const stops = (ids: string[]) => ({
  data: ids.map(id => ({ id, type: 'stop', attributes: { name: id.replace('place-', ''), ...AT[id] } })),
})

// Both buses: Harvard Square, then down North Harvard Street past the SEC stop (2553).
const BUS = ['place-harsq', '2551', '2553', '2554']

const VEHICLES = [
  // eastbound, stopped at Cleveland Circle: 2 stops before Washington Square
  { id: 'v1', type: 'vehicle', attributes: { current_status: 'STOPPED_AT' }, relationships: { stop: { data: { id: '70237' } } } },
  // westbound, heading into Kenmore: 1 stop before St. Mary's
  { id: 'v2', type: 'vehicle', attributes: { current_status: 'IN_TRANSIT_TO' }, relationships: { stop: { data: { id: '71151' } } } },
  // a 66 heading to the stop before the SEC; bus stops have no parent station
  { id: 'v3', type: 'vehicle', attributes: { current_status: 'IN_TRANSIT_TO' }, relationships: { stop: { data: { id: '2551' } } } },
]
const PARENTS = [
  { id: '70237', type: 'stop', attributes: {}, relationships: { parent_station: { data: { id: 'place-clmnl' } } } },
  { id: '71151', type: 'stop', attributes: {}, relationships: { parent_station: { data: { id: 'place-kencl' } } } },
  { id: '2551', type: 'stop', attributes: {}, relationships: { parent_station: { data: null } } },
]

const ROUTES: Record<string, unknown> = {
  '/routes/Green-C': {
    data: { id: 'Green-C', type: 'route', attributes: { direction_destinations: ['Cleveland Circle', 'Government Center'] } },
  },
  '/stops?filter%5Broute%5D=Green-C&filter%5Bdirection_id%5D=1': stops(EAST),
  '/stops?filter%5Broute%5D=Green-C&filter%5Bdirection_id%5D=0': stops(WEST),
  '/routes/66': {
    data: { id: '66', type: 'route', attributes: { direction_destinations: ['Harvard Square', 'Nubian Station'] } },
  },
  '/routes/86': {
    data: { id: '86', type: 'route', attributes: { direction_destinations: ['Harvard Square', 'Reservoir Station'] } },
  },
  '/stops?filter%5Broute%5D=66&filter%5Bdirection_id%5D=1': stops(BUS),
  '/stops?filter%5Broute%5D=86&filter%5Bdirection_id%5D=1': stops(BUS),
  '/vehicles?filter%5Broute%5D=Green-C%2C66%2C86&include=stop': {
    data: VEHICLES,
    included: PARENTS,
  },
  '/vehicles?filter%5Broute%5D=Green-C&include=stop': { data: VEHICLES.slice(0, 2), included: PARENTS },
  '/vehicles?filter%5Broute%5D=66%2C86&include=stop': { data: VEHICLES.slice(2), included: PARENTS },

  '/predictions?filter%5Bstop%5D=2553&filter%5Broute%5D=66&filter%5Bdirection_id%5D=1': {
    data: [
      { id: 'p4', type: 'prediction', attributes: { arrival_time: at(7), status: null }, relationships: { vehicle: { data: { id: 'v3' } } } },
    ],
  },
  '/predictions?filter%5Bstop%5D=2553&filter%5Broute%5D=86&filter%5Bdirection_id%5D=1': { data: [] },
  '/predictions?filter%5Bstop%5D=place-bcnwa&filter%5Broute%5D=Green-C&filter%5Bdirection_id%5D=1': {
    data: [
      { id: 'p2', type: 'prediction', attributes: { arrival_time: at(11), status: null }, relationships: { vehicle: { data: null } } },
      { id: 'p1', type: 'prediction', attributes: { arrival_time: at(4), status: null }, relationships: { vehicle: { data: { id: 'v1' } } } },
      { id: 'p0', type: 'prediction', attributes: { arrival_time: at(-2), status: null }, relationships: { vehicle: { data: null } } },
    ],
  },
  '/predictions?filter%5Bstop%5D=place-smary&filter%5Broute%5D=Green-C&filter%5Bdirection_id%5D=0': {
    data: [
      { id: 'p3', type: 'prediction', attributes: { arrival_time: null, departure_time: at(2), status: 'Approaching' }, relationships: { vehicle: { data: { id: 'v2' } } } },
    ],
  },
}

type Seen = { keys: (string | undefined)[]; statuses: (string | undefined)[]; toasts: string[]; notified: string[] }

/**
 * `here` is what CoreLocationCLI prints; left out, it isn't allowed to say where this Mac is.
 * `shellKey` is the MBTA_API_KEY the login shell exports; left out, it exports none.
 */
function fakeMbta(on: On, seen: Seen, status = 200, here?: string, shellKey = '') {
  on('session.start', ($, e) => ({ cwd: e.cwd }))
  on('command.register', ($, e) => ({ value: { command: e.name } }))
  on('ui.status', ($, e) => {
    seen.statuses.push(e.text)
    return { value: undefined }
  })
  on('ui.toast', ($, e) => {
    seen.toasts.push(e.text)
    return { value: undefined }
  })
  on('process.run', ($, e) => {
    const ran = (exitCode: number, stdout: string) => ({
      value: { exitCode, stdout, stderr: '', isStdoutTruncated: false, isStderrTruncated: false },
    })
    if (e.argv[0] === 'CoreLocationCLI') return here === undefined ? ran(1, '') : ran(0, `${here}\n`)
    if (e.argv[1] === '-ic') return ran(0, `some shell banner\nMBTA_API_KEY=${shellKey}\n`)
    seen.notified.push(e.argv.join(' '))
    return ran(0, '')
  })
  on('http.fetch', ($, e) => {
    const path = e.url.replace('https://api-v3.mbta.com', '')
    seen.keys.push(e.init?.headers?.['x-api-key'])
    const body = ROUTES[path]
    if (status !== 200) return { value: { status, ok: false, headers: {}, text: '' } }
    if (body === undefined) return { value: { status: 404, ok: false, headers: {}, text: `no fake for ${path}` } }
    return { value: { status: 200, ok: true, headers: {}, text: JSON.stringify(body) } }
  })
}

const START = { cwd: '/', surface: 'terminal', isInteractive: true } as const
const RUN = {
  command: 'greenline',
  args: '',
  origin: { kind: 'composer' },
  presentation: { isFullscreen: false, columns: 120 },
} as const
test('status line shows every stop when this Mac cannot say where it is', { options: { api_key: 'secret' } }, async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen)

  await $.session.start(START)
  await clock.settle()

  // four stops is a lot for one line: just the next arrival at each
  expect(seen.statuses.at(-1)).toBe(
    "🚋 Wash Sq → Gov Ctr 4m · 🚋 St Mary's → Clev Cir 2m · 🚌 66 SEC → Nubian 7m · 🚌 86 SEC → Reservoir: none",
  )
  expect(seen.keys.every(k => k === 'secret')).toBe(true)

  // re-polls vehicles + all four stops every 30s; the route layout is cached
  const before = seen.keys.length
  await clock.advance(30_000)
  expect(seen.keys.length - before).toBe(5)

  const out = await $.command.run(RUN)
  expect(out.text).toContain('4 min · 2 stops away · at clmnl')
  expect(out.text).toContain('2 min · 1 stop away · → kencl · Approaching')
  expect(out.text).toContain('66 SEC → Nubian (N Harvard St @ S Campus Dr)\n  7 min · 1 stop away · → 2551')
  expect(out.text).toContain('86 SEC → Reservoir (N Harvard St @ S Campus Dr)\n  no buses predicted')
  expect(out.text).toContain("Showing every stop: this Mac's location isn't available.")
})

for (const [here, place, status, hidden, toast] of [
  [NEAR_WASH_SQ, 'Washington Square', '🚋 Wash Sq → Gov Ctr 2m (2 stops), 9m', ["St Mary's", '66 SEC'], '🚋 Wash Sq → Gov Ctr: train in 4 min (2 stops away)'],
  [NEAR_ST_MARYS, "St. Mary's Street", "🚋 St Mary's → Clev Cir now (1 stop)", ['Wash Sq', '66 SEC'], "🚋 St Mary's → Clev Cir: train in 2 min (1 stop away)"],
  [AT_SEC, 'SEC', '🚌 66 SEC → Nubian 5m (1 stop) · 🚌 86 SEC → Reservoir: none', ['Wash Sq', "St Mary's"], '🚌 66 SEC → Nubian: bus in 5 min (1 stop away)'],
] as const) {
  test(`near ${place}, shows and alerts only for that stop`, async ($, on) => {
    const clock = mock.clock(on, { now: NOW })
    mock.env(on, {})
    const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
    fakeMbta(on, seen, 200, here)
    await $.session.start(START)
    await clock.settle()
    await clock.advance(2 * 60_000)

    // two minutes after the start
    expect(seen.statuses.at(-1)).toBe(status)

    const out = await $.command.run(RUN)
    for (const other of hidden) expect(out.text).not.toContain(other)
    expect(out.text).toContain(`Showing ${place} only`)
    expect(seen.toasts).toEqual([toast])
  })
}

test('falls back to MBTA_API_KEY and reports API errors', async ($, on) => {
  mock.clock(on, { now: NOW })
  mock.env(on, { MBTA_API_KEY: 'from-env' })
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen, 403)

  await $.session.start(START)
  const out = await $.command.run(RUN)
  expect(out.text).toBe('MBTA: MBTA API 403 (check api_key)')
  expect(seen.keys[0]).toBe('from-env')

  expect(seen.statuses.at(-1)).toBe('🚋 MBTA: MBTA API 403 (check api_key)')
})

test('takes the key from the login shell when the session has none', async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  mock.env(on, {})
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen, 200, undefined, 'from-shell')
  await $.session.start(START)
  await clock.settle()
  expect(seen.keys.length).toBeGreaterThan(0)
  expect(seen.keys.every(k => k === 'from-shell')).toBe(true)
})

test('leaves the MBTA alone for a minute after a 429', async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  mock.env(on, {})
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen, 429)
  await $.session.start(START)
  await clock.settle()
  expect(seen.statuses.at(-1)).toBe('🚋 MBTA: MBTA API 429 (rate limited)')

  const before = seen.keys.length
  await clock.advance(30_000)
  expect(seen.keys.length).toBe(before)
  await clock.advance(60_000)
  expect(seen.keys.length).toBeGreaterThan(before)
})

test('alerts once per train or bus when it is 5 minutes out', async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  mock.env(on, {})
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen)

  // at start: Washington Sq's 4-minute train and St. Mary's 2-minute train are already inside 5
  await $.session.start(START)
  await clock.settle()
  expect(seen.toasts).toEqual([
    '🚋 Wash Sq → Gov Ctr: train in 4 min (2 stops away)',
    "🚋 St Mary's → Clev Cir: train in 2 min (1 stop away)",
  ])
  expect(seen.notified[0]).toBe(
    'osascript -e display notification "Wash Sq → Gov Ctr: train in 4 min (2 stops away)" with title "MBTA" sound name "Glass"',
  )

  // the same trains don't alert again
  await clock.advance(30_000)
  expect(seen.toasts.length).toBe(2)

  // two minutes in, the 7-minute bus is 5 out; six minutes in, so is the 11-minute train
  await clock.advance(5 * 60_000 + 30_000)
  expect(seen.toasts.slice(2)).toEqual([
    '🚌 66 SEC → Nubian: bus in 5 min (1 stop away)',
    '🚋 Wash Sq → Gov Ctr: train in 5 min',
  ])
  expect(seen.notified.length).toBe(4)
})

test('desktop_notify off keeps alerts inside Claude Code', { options: { desktop_notify: false } }, async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  mock.env(on, {})
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen)
  await $.session.start(START)
  await clock.settle()
  expect(seen.toasts.length).toBe(2)
  expect(seen.notified).toEqual([])
})

test('alerts off announces nothing and keeps the status line', { options: { alerts: false } }, async ($, on) => {
  const clock = mock.clock(on, { now: NOW })
  mock.env(on, {})
  const seen: Seen = { keys: [], statuses: [], toasts: [], notified: [] }
  fakeMbta(on, seen)
  await $.session.start(START)
  await clock.settle()
  await clock.advance(6 * 60_000)
  expect(seen.toasts).toEqual([])
  expect(seen.notified).toEqual([])
  expect(seen.statuses.at(-1)).toContain('Wash Sq → Gov Ctr')
})
