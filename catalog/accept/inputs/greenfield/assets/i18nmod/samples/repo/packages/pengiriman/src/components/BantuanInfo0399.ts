// pengiriman/components/BantuanInfo0399.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanInfo0399(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.action'));
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  lines.push(t ('pengiriman.summary.help'));
  lines.push(t('pengiriman.error.title'));
  lines.push(t('pengiriman.error.label'));
  return lines;
}

