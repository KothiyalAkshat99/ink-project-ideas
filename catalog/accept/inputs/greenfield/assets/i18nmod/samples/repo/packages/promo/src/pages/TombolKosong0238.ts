// promo/pages/TombolKosong0238.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKosong0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.note'));
  lines.push(t('promo.summary.caption', { amount: fmtRp(total) }));
  lines.push(t("promo.error.hint"));
  lines.push(t ('promo.summary.caption'));
  lines.push("pakai t('promo.detail.cta') untuk teks");
  lines.push(t('promo.dialog.help'));
  lines.push(tracker.t('klik'));
  return lines;
}

