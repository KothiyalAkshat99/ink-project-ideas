// pengiriman/components/TombolBantuan0390.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.footer.title"));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("pengiriman.header.help"));
  lines.push(t('pengiriman.error.cta'));
  lines.push(t('pengiriman.banner.label'));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.subtitle'));
  return lines;
}

