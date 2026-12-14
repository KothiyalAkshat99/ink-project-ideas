// pencarian/pages/CatatanRiwayat0367.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0367(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.subtitle'));
  lines.push("pakai t('pencarian.empty.subtitle') untuk teks");
  lines.push(t('pencarian.dialog.note', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.items', items.length));
  return lines;
}

