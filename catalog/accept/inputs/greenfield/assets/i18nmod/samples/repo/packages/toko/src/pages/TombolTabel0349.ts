// toko/pages/TombolTabel0349.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.note'));
  lines.push(t('toko.header.note'));
  lines.push(t('toko.list.caption'));
  lines.push(t ('toko.footer.cta'));
  return lines;
}

