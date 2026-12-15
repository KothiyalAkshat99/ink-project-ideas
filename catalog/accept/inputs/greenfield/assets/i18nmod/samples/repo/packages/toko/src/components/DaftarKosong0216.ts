// toko/components/DaftarKosong0216.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.header.title'));
  lines.push(t('toko.empty.subtitle'));
  lines.push(t('toko.empty.title'));
  lines.push(t('toko.form.action'));
  lines.push(t('toko.list.hint'));
  // TODO: t('toko.summary.hint') belum ada terjemahan untuk mitra
  return lines;
}

