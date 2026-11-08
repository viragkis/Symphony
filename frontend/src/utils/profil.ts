export const ESZKOZOK = [
  { kulcs: 'kezisulyzo', nev: 'Kézisúlyzó' },
  { kulcs: 'edzoterem', nev: 'Edzőterem' },
  { kulcs: 'yoga_tegla', nev: 'Yoga tégla' },
  { kulcs: 'ugrokotel', nev: 'Ugró kötél' },
  { kulcs: 'gumi_szalag', nev: 'Gumi szalag' },
] as const

export const CEL_INFO: Record<string, { nev: string; leiras: string }> = {
  fogyas: { nev: 'Fogyás', leiras: 'Több ismétlés, rövidebb pihenők.' },
  tomegnoveles: { nev: 'Tömegnövelés', leiras: 'Kevesebb ismétlés, nagyobb terhelés, hosszabb pihenők.' },
  altalanos: { nev: 'Általános fittség', leiras: 'Kiegyensúlyozott, közepes terhelés.' },
}