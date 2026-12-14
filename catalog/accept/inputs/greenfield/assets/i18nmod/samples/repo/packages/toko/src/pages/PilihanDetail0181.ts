// toko/pages/PilihanDetail0181.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0181(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.list.action'));
  lines.push("pakai t('toko.summary.help') untuk teks");
  lines.push(t('toko.error.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

