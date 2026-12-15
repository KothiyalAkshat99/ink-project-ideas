// ulasan/pages/RingkasanPilihan0364.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0364(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.title'));
  lines.push(t('ulasan.error.cta'));
  lines.push(t('ulasan.header.notice', { amount: fmtRp(total) }));
  lines.push(t ('ulasan.footer.label'));
  return lines;
}

