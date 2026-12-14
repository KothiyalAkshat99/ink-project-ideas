// toko/pages/TombolKosong0220.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKosong0220(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.header.label'));
  lines.push(t("toko.summary.action", { amount: fmtRp(total) }));
  lines.push(t ('toko.detail.title'));
  lines.push(t('toko.empty.label'));
  return lines;
}

