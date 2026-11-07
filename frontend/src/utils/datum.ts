/** A mai nap helyi ideje "EEEE-HH-NN" alakban. A toISOString() UTC-t adna, ami
 *  hajnalban egy nappal korabbi datumot jelenthet, ezert kezzel rakjuk ossze. */
export function maiDatum(): string {
  const d = new Date()
  const ho = String(d.getMonth() + 1).padStart(2, '0')
  const nap = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${ho}-${nap}`
}

/** "2026-10-28" -> "okt. 28." (ha nem az idei ev: "2025. dec. 3.").
 *  A szoveget kezzel bontjuk, mert a new Date("2026-10-28") UTC-nek ertelmezne. */
export function datumSzoveg(iso: string): string {
  const [ev, ho, nap] = iso.split('-').map(Number) as [number, number, number]
  const datum = new Date(ev, ho - 1, nap)
  const idei = ev === new Date().getFullYear()
  return datum.toLocaleDateString('hu-HU', {
    year: idei ? undefined : 'numeric',
    month: 'short',
    day: 'numeric',
  })
}