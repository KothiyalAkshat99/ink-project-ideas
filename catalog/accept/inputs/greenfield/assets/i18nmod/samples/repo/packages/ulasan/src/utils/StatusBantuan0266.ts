// ulasan/utils/StatusBantuan0266.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0266(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.action'));
  lines.push(t('ulasan.list.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.list.cta') untuk teks");
  return lines;
}

