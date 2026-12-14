// toko/components/KesalahanPilihan0204.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0204(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.note', { amount: fmtRp(total) }));
  lines.push(t("toko.form.caption", { amount: fmtRp(total) }));
  return lines;
}

