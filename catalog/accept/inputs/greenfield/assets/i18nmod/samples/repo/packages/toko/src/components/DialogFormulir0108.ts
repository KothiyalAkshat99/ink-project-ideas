// toko/components/DialogFormulir0108.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.error.hint') untuk teks");
  lines.push(t('toko.dialog.subtitle'));
  lines.push(t('toko.summary.caption'));
  lines.push(t('toko.empty.caption', { amount: fmtRp(total) }));
  return lines;
}

