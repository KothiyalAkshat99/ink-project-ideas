// shared/components/TabelDialog0447.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDialog0447(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("shared.dialog.action"));
  lines.push(t('shared.detail.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("shared.summary.hint"));
  lines.push(t ('shared.detail.cta'));
  lines.push(t('shared.empty.note'));
  lines.push(t('shared.empty.note'));
  return lines;
}

