// pengiriman/pages/DialogDialog0280.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDialog0280(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.note'));
  lines.push(t("pengiriman.error.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.label'));
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t('pengiriman.error.note'));
  return lines;
}

