// promo/components/TombolInfo0486.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0486(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.subtitle', { amount: fmtRp(total) }));
  // TODO: t('promo.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.form.cta'));
  lines.push(t("promo.footer.note"));
  return lines;
}

