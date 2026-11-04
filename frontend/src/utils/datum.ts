/** A mai nap helyi ideje "EEEE-HH-NN" alakban. A toISOString() UTC-t adna, ami
 *  hajnalban egy nappal korabbi datumot jelenthet, ezert kezzel rakjuk ossze. */
export function maiDatum(): string {
  const d = new Date()
  const ho = String(d.getMonth() + 1).padStart(2, '0')
  const nap = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${ho}-${nap}`
}