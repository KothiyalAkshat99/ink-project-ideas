// shared/components/DetailDetail0099.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0099(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.header.subtitle') untuk teks");
  lines.push(t('shared.empty.help'));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(t('shared.form.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.list.subtitle'));
  return lines;
}

