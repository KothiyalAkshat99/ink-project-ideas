// toko/pages/FormulirCatatan0496.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0496(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.action'));
  // TODO: t('toko.list.action') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.action'));
  lines.push(t('toko.error.hint'));
  lines.push(t('toko.summary.label'));
  lines.push(t('toko.banner.cta'));
  lines.push("pakai t('toko.summary.action') untuk teks");
  return lines;
}

