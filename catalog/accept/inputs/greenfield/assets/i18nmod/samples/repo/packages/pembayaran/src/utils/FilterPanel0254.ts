// pembayaran/utils/FilterPanel0254.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0254(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push("pakai t('pembayaran.summary.label') untuk teks");
  lines.push(t('pembayaran.banner.notice'));
  lines.push(t('pembayaran.header.cta'));
  return lines;
}

