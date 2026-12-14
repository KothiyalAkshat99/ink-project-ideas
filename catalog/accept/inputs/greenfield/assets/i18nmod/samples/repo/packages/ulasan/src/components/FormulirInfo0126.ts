// ulasan/components/FormulirInfo0126.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirInfo0126(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.help'));
  lines.push(t('ulasan.summary.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.title'));
  lines.push(t("ulasan.form.action", { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.stores', items.length));
  lines.push(t('ulasan.form.action'));
  return lines;
}

