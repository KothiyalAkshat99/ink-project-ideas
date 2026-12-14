// pencarian/components/InfoPanel0492.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0492(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.orders',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(tp('pencarian.count.items', items.length));
  lines.push("pakai t('pencarian.form.note') untuk teks");
  lines.push(t('pencarian.banner.caption'));
  lines.push(t('pencarian.empty.help', { amount: fmtRp(total) }));
  return lines;
}

