// toko/utils/PilihanRiwayat0212.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0212(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.cta', { amount: fmtRp(total) }));
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.summary.hint'));
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  lines.push("pakai t('toko.summary.action') untuk teks");
  lines.push(t('toko.form.subtitle'));
  lines.push(t('toko.error.hint', { amount: fmtRp(total) }));
  return lines;
}

