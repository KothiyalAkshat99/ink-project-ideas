// toko/utils/DetailDaftar0464.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDaftar0464(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.note'));
  lines.push(t('toko.detail.help'));
  lines.push("pakai t('toko.banner.action') untuk teks");
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.summary.cta'));
  lines.push(t ("toko.summary.notice"));
  return lines;
}

