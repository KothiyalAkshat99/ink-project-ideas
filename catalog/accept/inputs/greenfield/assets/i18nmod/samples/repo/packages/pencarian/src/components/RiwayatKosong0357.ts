// pencarian/components/RiwayatKosong0357.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKosong0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.detail.action"));
  lines.push(t('pencarian.error.hint'));
  lines.push(t('pencarian.list.cta'));
  lines.push(t('pencarian.empty.cta'));
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  return lines;
}

