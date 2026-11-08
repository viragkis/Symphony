export const ESZKOZOK = [
  { kulcs: 'kezisulyzo', nev: 'Kézisúlyzó' },
  { kulcs: 'edzoterem', nev: 'Edzőterem' },
] as const

export const CEL_INFO: Record<string, { nev: string; leiras: string }> = {
  fogyas: { nev: 'Fogyás', leiras: 'Több ismétlés, rövidebb pihenők.' },
  tomegnoveles: { nev: 'Tömegnövelés', leiras: 'Kevesebb ismétlés, nagyobb terhelés, hosszabb pihenők.' },
  altalanos: { nev: 'Általános fittség', leiras: 'Kiegyensúlyozott, közepes terhelés.' },
}