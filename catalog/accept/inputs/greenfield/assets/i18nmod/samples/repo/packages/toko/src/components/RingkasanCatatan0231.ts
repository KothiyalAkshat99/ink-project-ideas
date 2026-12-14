// toko/components/RingkasanCatatan0231.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.error.note') belum ada terjemahan untuk mitra
  lines.push(t('toko.header.action'));
  lines.push(t('toko.form.cta'));
  lines.push(t('toko.dialog.caption'));
  return lines;
}

