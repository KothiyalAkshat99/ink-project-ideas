// toko/pages/TombolBantuan0193.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.summary.subtitle') untuk teks");
  lines.push(t('toko.list.help', { amount: fmtRp(total) }));
  // TODO: t('toko.header.caption') belum ada terjemahan untuk mitra
  lines.push(t('toko.form.title'));
  lines.push(t('toko.header.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.header.cta'));
  return lines;
}

