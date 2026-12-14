// toko/components/TombolBantuan0408.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0408(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  lines.push(t("toko.error.caption"));
  lines.push(t('toko.detail.notice', { amount: fmtRp(total) }));
  return lines;
}

