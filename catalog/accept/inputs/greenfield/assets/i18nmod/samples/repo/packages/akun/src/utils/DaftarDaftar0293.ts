// akun/utils/DaftarDaftar0293.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.error.action", { amount: fmtRp(total) }));
  lines.push(t ('akun.list.action'));
  lines.push(t("akun.banner.hint"));
  return lines;
}

