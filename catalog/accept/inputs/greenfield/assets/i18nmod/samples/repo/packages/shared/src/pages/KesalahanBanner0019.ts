// shared/pages/KesalahanBanner0019.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.action'));
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('shared.detail.hint'));
  lines.push(t('shared.detail.subtitle'));
  lines.push(t('shared.form.notice', { amount: fmtRp(total) }));
  return lines;
}

