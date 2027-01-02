// MBTA V3 API: a handful of stops, each watched for one route in one direction.
// Pure logic plus the requests it makes; register.ts wires it to Claude Code.

export const API = 'https://api-v3.mbta.com'

export type Vehicle = 'train' | 'bus'

export type Watch = {
  /** Short label for the status line and the alerts. */
  label: string
  /** MBTA route id. */
  route: string
  vehicle: Vehicle
  /** Parent station id (`place-...`) for a train, the stop's own id for a bus. */
  stop: string
  /** Matched against the route's direction_destinations to pick a direction. */
  towards: string
  /** Used if the route lookup fails: the route's direction_id towards `towards`. */
  fallbackDirection: 0 | 1
  /** Shown in brackets after the label in /greenline. */
  note: string
  /** Where you board: only the one nearest you is shown. Watches at the same stop share it. */
  place: string
}

// Both buses board at N Harvard St @ S Campus Dr, the stop nearest Harvard's
// Science and Engineering Complex (SEC) on the side heading away from Harvard Square.
const SEC = { vehicle: 'bus', stop: '2553', fallbackDirection: 1, note: 'N Harvard St @ S Campus Dr', place: 'SEC' } as const

export const WATCHES: readonly Watch[] = [
  { label: 'Wash Sq → Gov Ctr', route: 'Green-C', vehicle: 'train', stop: 'place-bcnwa', towards: 'Government Center', fallbackDirection: 1, note: 'Green Line C', place: 'Washington Square' },
  { label: "St Mary's → Clev Cir", route: 'Green-C', vehicle: 'train', stop: 'place-smary', towards: 'Cleveland Circle', fallbackDirection: 0, note: 'Green Line C', place: "St. Mary's Street" },
  { label: '66 SEC → Nubian', route: '66', towards: 'Nubian', ...SEC },
  { label: '86 SEC → Reservoir', route: '86', towards: 'Reservoir', ...SEC },
]

export const ICON: Record<Vehicle, string> = { train: '🚋', bus: '🚌' }
const PLURAL: Record<Vehicle, string> = { train: 'trains', bus: 'buses' }
const ROUTES = [...new Set(WATCHES.map(w => w.route))]

export type Point = { latitude: number; longitude: number }

export type Arrival = {
  /** The MBTA's prediction id: one per vehicle per stop, stable while it approaches. */
  id: string
  minutes: number
  /** Stops between the vehicle and the watched stop; undefined when it isn't on the line yet. */
  stopsAway?: number
  /** Where the vehicle is now, e.g. "at Coolidge Corner" or "→ Summit Avenue". */
  where?: string
  /** The MBTA's own status text when it gives one ("Boarding", "Approaching"). */
  status?: string
}

export type Board = { watch: Watch; arrivals: Arrival[] }

export type Fetch = (path: string, params: Record<string, string>) => Promise<unknown>

type Resource = {
  id: string
  type: string
  attributes: Record<string, unknown>
  relationships?: Record<string, { data: { id: string } | null } | undefined>
}
type Doc = { data: Resource | Resource[]; included?: Resource[] }

const rel = (r: Resource | undefined, name: string): string | undefined =>
  r?.relationships?.[name]?.data?.id ?? undefined

/** Route layout: direction per watch, the stops of each route and direction in travel order, and where each stop is. */
export type Layout = {
  directions: number[]
  order: Record<string, string[]>
  names: Record<string, string>
  at: Record<string, Point>
}

const line = (route: string, dir: number) => `${route}/${dir}`

export async function loadLayout(fetch: Fetch): Promise<Layout> {
  const destinations: Record<string, string[]> = {}
  for (const id of ROUTES) {
    try {
      const route = (await fetch(`/routes/${id}`, {})) as Doc
      destinations[id] = ((route.data as Resource).attributes.direction_destinations as string[]) ?? []
    } catch {
      // fall back to the hardcoded directions below
    }
  }
  const directions = WATCHES.map(w => {
    const i = (destinations[w.route] ?? []).findIndex(d => d.toLowerCase().includes(w.towards.toLowerCase()))
    return i >= 0 ? i : w.fallbackDirection
  })
  const order: Record<string, string[]> = {}
  const names: Record<string, string> = {}
  const at: Record<string, Point> = {}
  for (const [i, w] of WATCHES.entries()) {
    const dir = directions[i]!
    if (order[line(w.route, dir)]) continue
    const stops = (await fetch('/stops', { 'filter[route]': w.route, 'filter[direction_id]': String(dir) })) as Doc
    order[line(w.route, dir)] = (stops.data as Resource[]).map(s => {
      names[s.id] = String(s.attributes.name)
      const { latitude, longitude } = s.attributes
      if (typeof latitude === 'number' && typeof longitude === 'number') at[s.id] = { latitude, longitude }
      return s.id
    })
  }
  return { directions, order, names, at }
}

/** The place of the watched stop nearest `here`; undefined when no watched stop's position is known. */
export function placeNear(here: Point, layout: Layout): string | undefined {
  let best: { place: string; distance: number } | undefined
  for (const w of WATCHES) {
    const stop = layout.at[w.stop]
    if (!stop) continue
    // flat-map distance, good enough across one city
    const dy = stop.latitude - here.latitude
    const dx = (stop.longitude - here.longitude) * Math.cos((here.latitude * Math.PI) / 180)
    const distance = dx * dx + dy * dy
    if (!best || distance < best.distance) best = { place: w.place, distance }
  }
  return best?.place
}

/** Where each vehicle on the watched routes is: its stop (the parent station, if it has one) and its status there. */
export type Positions = Record<string, { station: string; status: string }>

export function positionsOf(doc: Doc): Positions {
  const parents: Record<string, string> = {}
  for (const s of doc.included ?? []) {
    if (s.type === 'stop') parents[s.id] = rel(s, 'parent_station') ?? s.id
  }
  const out: Positions = {}
  for (const v of doc.data as Resource[]) {
    const stop = rel(v, 'stop')
    if (stop === undefined) continue
    out[v.id] = { station: parents[stop] ?? stop, status: String(v.attributes.current_status ?? '') }
  }
  return out
}

export function arrivalsOf(
  doc: Doc,
  watch: Watch,
  stopsInOrder: string[],
  positions: Positions,
  names: Record<string, string>,
  now: number,
): Arrival[] {
  const target = stopsInOrder.indexOf(watch.stop)
  const out: Arrival[] = []
  for (const p of doc.data as Resource[]) {
    const time = (p.attributes.arrival_time ?? p.attributes.departure_time) as string | null
    if (!time) continue
    const minutes = Math.round((Date.parse(time) - now) / 60000)
    if (minutes < 0) continue
    const arrival: Arrival = { id: p.id, minutes }
    if (typeof p.attributes.status === 'string' && p.attributes.status) arrival.status = p.attributes.status
    const vehicle = rel(p, 'vehicle')
    const at = vehicle === undefined ? undefined : positions[vehicle]
    const here = at === undefined ? -1 : stopsInOrder.indexOf(at.station)
    if (at !== undefined && here >= 0 && target >= 0 && here <= target) {
      arrival.stopsAway = target - here
      const name = names[at.station] ?? at.station
      arrival.where = at.status === 'STOPPED_AT' ? `at ${name}` : `→ ${name}`
    }
    out.push(arrival)
  }
  return out.sort((a, b) => a.minutes - b.minutes)
}

/** The boards of the watches at `place`, or of every watch when no place is given. */
export async function loadBoards(fetch: Fetch, layout: Layout, now: number, place?: string): Promise<Board[]> {
  const shown = WATCHES.map((watch, i) => ({ watch, dir: layout.directions[i] ?? watch.fallbackDirection })).filter(
    ({ watch }) => place === undefined || watch.place === place,
  )
  const routes = ROUTES.filter(route => shown.some(({ watch }) => watch.route === route))
  const positions = positionsOf((await fetch('/vehicles', { 'filter[route]': routes.join(','), include: 'stop' })) as Doc)
  return Promise.all(
    shown.map(async ({ watch, dir }) => {
      const doc = (await fetch('/predictions', {
        'filter[stop]': watch.stop,
        'filter[route]': watch.route,
        'filter[direction_id]': String(dir),
      })) as Doc
      return { watch, arrivals: arrivalsOf(doc, watch, layout.order[line(watch.route, dir)] ?? [], positions, layout.names, now) }
    }),
  )
}

const mins = (a: Arrival) => (a.minutes === 0 ? 'now' : `${a.minutes}m`)

function away(a: Arrival): string {
  if (a.stopsAway === undefined) return ''
  if (a.stopsAway === 0) return a.where?.startsWith('at ') ? ' (boarding)' : ' (arriving)'
  return ` (${a.stopsAway} stop${a.stopsAway === 1 ? '' : 's'})`
}

/** The next two arrivals at one stop, the first with how many stops out it is. */
function times(arrivals: Arrival[]): string {
  const [first, second] = arrivals
  return `${mins(first!)}${away(first!)}${second ? `, ${mins(second)}` : ''}`
}

/** One line: the next arrivals at each stop shown, cut to the first when there are many stops to fit. */
export function statusLine(boards: Board[]): string {
  return boards
    .map(({ watch, arrivals }) => {
      const label = `${ICON[watch.vehicle]} ${watch.label}`
      if (arrivals.length === 0) return `${label}: none`
      return `${label} ${boards.length > 2 ? mins(arrivals[0]!) : times(arrivals)}`
    })
    .join(' · ')
}

export type Alert = { vehicle: Vehicle; text: string }

/**
 * Trains and buses that have come within `withinMinutes` of their stop since
 * the last check: one alert per vehicle, never repeated. `alerted` is the
 * memory of which were announced; ids no longer predicted are dropped.
 */
export function dueAlerts(boards: Board[], withinMinutes: number, alerted: Set<string>): Alert[] {
  const live = new Set<string>()
  const out: Alert[] = []
  for (const { watch, arrivals } of boards) {
    for (const a of arrivals) {
      live.add(a.id)
      if (a.minutes > withinMinutes || alerted.has(a.id)) continue
      alerted.add(a.id)
      const when = a.minutes === 0 ? 'now' : `in ${a.minutes} min`
      const where = a.stopsAway === undefined ? '' : ` (${a.stopsAway} stop${a.stopsAway === 1 ? '' : 's'} away)`
      out.push({ vehicle: watch.vehicle, text: `${watch.label}: ${watch.vehicle} ${when}${where}` })
    }
  }
  for (const id of alerted) if (!live.has(id)) alerted.delete(id)
  return out
}

/** The /greenline answer: the next three arrivals per stop, with where each is. */
export function detail(boards: Board[]): string {
  return boards
    .map(({ watch, arrivals }) => {
      const head = `${watch.label} (${watch.note})`
      if (arrivals.length === 0) return `${head}\n  no ${PLURAL[watch.vehicle]} predicted`
      const rows = arrivals.slice(0, 3).map(a => {
        const bits = [a.minutes === 0 ? 'now' : `${a.minutes} min`]
        if (a.stopsAway !== undefined) bits.push(`${a.stopsAway} stop${a.stopsAway === 1 ? '' : 's'} away`)
        if (a.where) bits.push(a.where)
        if (a.status) bits.push(a.status)
        return `  ${bits.join(' · ')}`
      })
      return [head, ...rows].join('\n')
    })
    .join('\n\n')
}
