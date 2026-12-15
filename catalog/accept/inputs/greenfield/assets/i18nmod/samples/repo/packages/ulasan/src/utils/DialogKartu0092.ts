// ulasan/utils/DialogKartu0092.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0092(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.cta'));
  lines.push(tp('ulasan.count.orders', items.length));
  lines.push(t('ulasan.empty.action'));
  lines.push(t('ulasan.form.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.subtitle'));
  lines.push(t("ulasan.detail.hint"));
  return lines;
}

