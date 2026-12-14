// promo/components/RiwayatBantuan0288.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0288(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.subtitle'));
  lines.push(t("promo.form.action"));
  lines.push(t('promo.form.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.dialog.notice', { amount: fmtRp(total) }));
  // TODO: t('promo.summary.hint') belum ada terjemahan untuk mitra
  return lines;
}

