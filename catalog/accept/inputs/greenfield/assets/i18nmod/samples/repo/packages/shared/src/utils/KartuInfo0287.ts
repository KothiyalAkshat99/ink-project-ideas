// shared/utils/KartuInfo0287.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0287(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.subtitle'));
  lines.push(t('shared.form.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  return lines;
}

