// Tipe untuk pustaka internal (vendor tidak ada di repo ini).
declare module '@kedai/lang' {
  export function t(key: string, params?: Record<string, unknown>): string;
  export function tp(key: string, n: number, params?: Record<string, unknown>): string;
  export function fmtDate(d: Date, zone?: string): string;
}
declare module '@kedai/i18n' {
  export function msg(key: string, params?: Record<string, unknown>): string;
  export function msgDynamic(prefix: string, rest: string | number, params?: Record<string, unknown>): string;
  export function formatDate(d: Date, opts: { timeZone: string }): string;
}
