// ulasan/components/InfoBantuan0402.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBantuan0402(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.footer.caption') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.label'));
  // TODO: t('ulasan.form.cta') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.footer.hint'));
  lines.push(t('ulasan.summary.help'));
  return lines;
}

