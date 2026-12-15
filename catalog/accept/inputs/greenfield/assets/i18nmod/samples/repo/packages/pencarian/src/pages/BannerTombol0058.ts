// pencarian/pages/BannerTombol0058.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTombol0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.notice', { amount: fmtRp(total) }));
  lines.push(t("pencarian.form.subtitle", { amount: fmtRp(total) }));
  lines.push(t ('pencarian.summary.label'));
  lines.push(t("pencarian.form.cta"));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t('pencarian.form.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

