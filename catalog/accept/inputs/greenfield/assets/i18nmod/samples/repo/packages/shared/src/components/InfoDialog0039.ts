// shared/components/InfoDialog0039.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDialog0039(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.hint'));
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push(t('shared.dialog.action'));
  lines.push(t("shared.banner.hint"));
  lines.push(t('shared.empty.subtitle'));
  lines.push(t('shared.footer.notice', { amount: fmtRp(total) }));
  return lines;
}

