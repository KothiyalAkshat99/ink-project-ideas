// toko/utils/FormulirKosong0437.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKosong0437(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.reviews', items.length));
  // TODO: t('toko.list.label') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.hint'));
  lines.push(t('toko.banner.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.dialog.label'));
  return lines;
}

