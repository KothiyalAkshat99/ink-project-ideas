// shared/components/InfoTabel0459.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0459(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  lines.push(tp('shared.count.items', items.length));
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(t ('shared.error.title'));
  lines.push(t('shared.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.subtitle'));
  return lines;
}

