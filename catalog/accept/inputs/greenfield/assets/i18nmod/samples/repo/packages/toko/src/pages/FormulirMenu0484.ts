// toko/pages/FormulirMenu0484.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0484(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.action'));
  lines.push(t('toko.list.caption', { amount: fmtRp(total) }));
  lines.push(t('toko.summary.subtitle'));
  lines.push(t ('toko.dialog.help'));
  lines.push("pakai t('toko.error.title') untuk teks");
  lines.push(t('toko.list.notice'));
  return lines;
}

