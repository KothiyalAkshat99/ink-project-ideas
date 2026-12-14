// pencarian/utils/RiwayatDetail0050.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0050(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(t ('pencarian.summary.notice'));
  lines.push(t('pencarian.header.note'));
  lines.push(t('pencarian.empty.title'));
  return lines;
}

