// shared/components/RingkasanKartu0222.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0222(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.notice'));
  lines.push(t('shared.empty.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  return lines;
}

