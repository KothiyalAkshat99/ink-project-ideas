// pencarian/utils/InfoKesalahan0047.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.note'));
  lines.push(
    tp(
      "pencarian.count.photos",
      items.length,
    ),
  );
  lines.push(t('pencarian.detail.subtitle'));
  return lines;
}

