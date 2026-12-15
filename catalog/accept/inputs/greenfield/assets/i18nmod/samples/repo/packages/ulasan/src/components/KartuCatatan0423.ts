// ulasan/components/KartuCatatan0423.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuCatatan0423(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.action'));
  lines.push(tp("ulasan.count.items", items.length));
  lines.push(t ('ulasan.dialog.subtitle'));
  lines.push(tp('ulasan.count.stores', items.length));
  // TODO: t('ulasan.form.help') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.empty.hint'));
  return lines;
}

