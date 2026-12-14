// pencarian/utils/RingkasanPanel0239.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPanel0239(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t('pencarian.banner.cta', { amount: fmtRp(total) }));
  // TODO: t('pencarian.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.detail.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

