// ulasan/components/KartuKesalahan0333.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKesalahan0333(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.caption'));
  lines.push("pakai t('ulasan.list.action') untuk teks");
  lines.push(t('ulasan.header.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.label'));
  return lines;
}

