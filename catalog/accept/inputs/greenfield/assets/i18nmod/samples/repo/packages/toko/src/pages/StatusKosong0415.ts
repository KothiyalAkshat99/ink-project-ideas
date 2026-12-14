// toko/pages/StatusKosong0415.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0415(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.detail.caption') belum ada terjemahan untuk mitra
  lines.push(t('toko.summary.title'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.banner.label'));
  // TODO: t('toko.header.label') belum ada terjemahan untuk mitra
  lines.push(t('toko.empty.caption'));
  lines.push(t("toko.header.cta"));
  return lines;
}

