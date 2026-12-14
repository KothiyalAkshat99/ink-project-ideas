// pencarian/pages/CatatanFormulir0079.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0079(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.banner.label'));
  lines.push(t('pencarian.detail.action', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push(t('pencarian.empty.caption'));
  lines.push("pakai t('pencarian.header.subtitle') untuk teks");
  lines.push(t('pencarian.form.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.caption'));
  return lines;
}

