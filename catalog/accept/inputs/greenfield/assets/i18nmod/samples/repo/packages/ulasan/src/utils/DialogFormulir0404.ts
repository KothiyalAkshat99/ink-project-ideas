// ulasan/utils/DialogFormulir0404.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0404(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.action'));
  lines.push(t(`shipping.courier.${status}`));
  lines.push(t('ulasan.header.label', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.photos', items.length));
  return lines;
}

