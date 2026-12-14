// pencarian/pages/CatatanMenu0475.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanMenu0475(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp("pencarian.count.items", items.length));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pencarian.summary.title'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pencarian.list.cta') untuk teks");
  return lines;
}

