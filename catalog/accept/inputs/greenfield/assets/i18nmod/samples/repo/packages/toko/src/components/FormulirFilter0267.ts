// toko/components/FormulirFilter0267.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0267(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.help'));
  return lines;
}

