// promo/components/InfoTabel0279.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.form.title') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('promo.detail.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.dialog.help'));
  lines.push(t ('promo.summary.cta'));
  lines.push(t('promo.banner.hint'));
  return lines;
}

