// pencarian/components/DialogTombol0480.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTombol0480(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.hint'));
  lines.push(t("pencarian.footer.note"));
  lines.push(t('pencarian.form.action', { amount: fmtRp(total) }));
  lines.push(t("pencarian.form.hint"));
  lines.push(t('pencarian.empty.note'));
  lines.push(t('pencarian.error.action', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.reviews', items.length));
  return lines;
}

