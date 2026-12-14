// shared/utils/KosongDetail0365.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t("shared.form.label"));
  lines.push(t('shared.summary.notice'));
  lines.push(t ('shared.detail.cta'));
  lines.push(t("shared.empty.action"));
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

