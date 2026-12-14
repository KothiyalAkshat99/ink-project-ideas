// promo/utils/DaftarKartu0347.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0347(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.note', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.title'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.summary.title'));
  lines.push(t("promo.list.subtitle"));
  lines.push(tracker.t('klik'));
  return lines;
}

