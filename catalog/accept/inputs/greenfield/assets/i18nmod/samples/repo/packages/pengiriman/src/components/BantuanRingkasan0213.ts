// pengiriman/components/BantuanRingkasan0213.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRingkasan0213(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(t("pengiriman.empty.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.subtitle', { amount: fmtRp(total) }));
  return lines;
}

