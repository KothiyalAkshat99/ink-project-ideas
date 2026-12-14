// toko/components/KesalahanInfo0234.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.summary.title') untuk teks");
  lines.push(t('toko.banner.cta'));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.summary.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

