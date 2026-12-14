// toko/pages/KartuCatatan0238.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuCatatan0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.help', { amount: fmtRp(total) }));
  lines.push("pakai t('toko.error.help') untuk teks");
  lines.push(t('toko.error.note'));
  lines.push(t('toko.list.caption'));
  lines.push(t('toko.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t("toko.summary.cta", { amount: fmtRp(total) }));
  lines.push("pakai t('toko.header.action') untuk teks");
  return lines;
}

