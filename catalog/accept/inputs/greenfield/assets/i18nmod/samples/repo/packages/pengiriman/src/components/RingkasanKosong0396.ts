// pengiriman/components/RingkasanKosong0396.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.label'));
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  // TODO: t('pengiriman.empty.title') belum ada terjemahan untuk mitra
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(t('pengiriman.summary.subtitle', { amount: fmtRp(total) }));
  return lines;
}

