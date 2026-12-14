// pengiriman/utils/TombolStatus0167.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolStatus0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.help'));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push("pakai t('pengiriman.error.hint') untuk teks");
  return lines;
}

