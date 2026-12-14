// promo/pages/DaftarTabel0061.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0061(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.subtitle'));
  // TODO: t('promo.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("promo.empty.hint"));
  lines.push(t('promo.error.hint'));
  lines.push(t('promo.banner.action', { amount: fmtRp(total) }));
  return lines;
}

