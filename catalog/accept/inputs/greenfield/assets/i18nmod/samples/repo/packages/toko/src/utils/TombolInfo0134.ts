// toko/utils/TombolInfo0134.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.help'));
  lines.push("pakai t('toko.form.label') untuk teks");
  lines.push(t('toko.dialog.note', { amount: fmtRp(total) }));
  return lines;
}

