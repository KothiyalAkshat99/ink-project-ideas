// shared/components/TabelPanel0066.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPanel0066(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.banner.cta') untuk teks");
  lines.push(t('shared.detail.cta'));
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  return lines;
}

