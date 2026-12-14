// toko/pages/FilterRingkasan0478.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRingkasan0478(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.dialog.title"));
  lines.push(t('toko.detail.title', { amount: fmtRp(total) }));
  // TODO: t('toko.detail.caption') belum ada terjemahan untuk mitra
  lines.push(t ('toko.header.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.banner.subtitle', { amount: fmtRp(total) }));
  return lines;
}

