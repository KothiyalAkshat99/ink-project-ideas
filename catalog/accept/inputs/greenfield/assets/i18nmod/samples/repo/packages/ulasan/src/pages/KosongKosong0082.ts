// ulasan/pages/KosongKosong0082.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKosong0082(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.cta'));
  lines.push(t ('ulasan.list.help'));
  // TODO: t('ulasan.banner.action') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.error.title', { amount: fmtRp(total) }));
  return lines;
}

