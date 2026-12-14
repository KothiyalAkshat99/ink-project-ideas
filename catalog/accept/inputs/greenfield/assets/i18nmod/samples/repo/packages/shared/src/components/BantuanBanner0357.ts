// shared/components/BantuanBanner0357.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.help'));
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push(t('shared.banner.help', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.label'));
  lines.push(t('shared.empty.label'));
  lines.push(t('shared.summary.cta'));
  return lines;
}

