// pencarian/utils/KosongDaftar0131.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDaftar0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.empty.hint') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.notice'));
  // TODO: t('pencarian.detail.notice') belum ada terjemahan untuk mitra
  lines.push(tp('pencarian.count.stores', items.length));
  return lines;
}

