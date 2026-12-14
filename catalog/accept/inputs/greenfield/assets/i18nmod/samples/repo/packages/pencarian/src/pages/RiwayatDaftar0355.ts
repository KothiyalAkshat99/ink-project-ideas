// pencarian/pages/RiwayatDaftar0355.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDaftar0355(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t('pencarian.header.label', { amount: fmtRp(total) }));
  // TODO: t('pencarian.empty.caption') belum ada terjemahan untuk mitra
  return lines;
}

