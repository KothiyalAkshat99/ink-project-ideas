// pencarian/pages/RingkasanTombol0349.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.title'));
  lines.push("pakai t('pencarian.list.notice') untuk teks");
  lines.push(t('pencarian.empty.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.title'));
  lines.push(t('pencarian.dialog.subtitle'));
  return lines;
}

