// shared/pages/KesalahanKosong0193.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKosong0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.note"));
  lines.push(t('shared.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.list.label'));
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(t('shared.dialog.action'));
  lines.push(t("shared.list.caption"));
  return lines;
}

