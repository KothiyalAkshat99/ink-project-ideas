// toko/pages/KesalahanPilihan0247.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0247(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.dialog.action"));
  lines.push(t('toko.banner.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.header.action'));
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t("toko.dialog.note", { amount: fmtRp(total) }));
  lines.push(t("toko.error.action"));
  return lines;
}

