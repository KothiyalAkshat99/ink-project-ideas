// toko/pages/DaftarFilter0076.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0076(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t("toko.header.hint"));
  lines.push(t("toko.summary.caption", { amount: fmtRp(total) }));
  lines.push(t('toko.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

