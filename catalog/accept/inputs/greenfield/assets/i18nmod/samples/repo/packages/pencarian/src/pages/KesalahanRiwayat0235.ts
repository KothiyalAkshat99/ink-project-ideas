// pencarian/pages/KesalahanRiwayat0235.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0235(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.title'));
  lines.push(t('pencarian.form.help'));
  lines.push("pakai t('pencarian.empty.help') untuk teks");
  return lines;
}

