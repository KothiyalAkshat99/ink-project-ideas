// shared/components/BannerMenu0444.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerMenu0444(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.label'));
  lines.push(t('shared.error.hint'));
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  lines.push(t('shared.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t ('shared.footer.notice'));
  return lines;
}

