// ulasan/components/TabelStatus0429.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelStatus0429(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.form.hint') belum ada terjemahan untuk mitra
  lines.push(tp('ulasan.count.orders', items.length));
  lines.push(t("ulasan.error.title"));
  lines.push(t("ulasan.header.notice", { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.cta'));
  lines.push(t('ulasan.footer.help'));
  return lines;
}

