// shared/pages/DialogDetail0115.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDetail0115(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.action'));
  lines.push(t("shared.error.action"));
  lines.push(t('shared.header.help'));
  lines.push(t('shared.dialog.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(t("shared.banner.label"));
  lines.push(t('shared.error.notice'));
  return lines;
}

