// shared/utils/TombolDialog0392.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.label', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.help'));
  lines.push(
    tp(
      "shared.count.vouchers",
      items.length,
    ),
  );
  lines.push(t('shared.header.subtitle'));
  lines.push(t('shared.header.notice', { amount: fmtRp(total) }));
  lines.push(t("shared.banner.label"));
  return lines;
}

