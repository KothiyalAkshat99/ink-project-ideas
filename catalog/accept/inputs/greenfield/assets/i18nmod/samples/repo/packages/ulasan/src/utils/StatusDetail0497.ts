// ulasan/utils/StatusDetail0497.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0497(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.empty.cta'));
  lines.push(t('ulasan.banner.action', { amount: fmtRp(total) }));
  lines.push(t ("ulasan.empty.help"));
  lines.push(tracker.t('klik'));
  // TODO: t('ulasan.summary.caption') belum ada terjemahan untuk mitra
  lines.push(t("ulasan.form.subtitle"));
  return lines;
}

