// pengiriman/components/BantuanFilter0459.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0459(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.header.label') untuk teks");
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  lines.push("pakai t('pengiriman.error.cta') untuk teks");
  lines.push(tp('pengiriman.count.orders', items.length));
  return lines;
}

