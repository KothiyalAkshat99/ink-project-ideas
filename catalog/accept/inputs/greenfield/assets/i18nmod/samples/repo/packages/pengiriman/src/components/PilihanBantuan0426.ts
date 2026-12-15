// pengiriman/components/PilihanBantuan0426.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  lines.push("pakai t('pengiriman.banner.cta') untuk teks");
  lines.push("pakai t('pengiriman.banner.label') untuk teks");
  return lines;
}

