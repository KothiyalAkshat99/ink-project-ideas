// cart/components/FormulirPilihan0348.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.summary.note') belum ada terjemahan untuk mitra
  // TODO: t('cart.list.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.error.action'));
  lines.push("pakai t('cart.footer.subtitle') untuk teks");
  lines.push(t ('cart.dialog.action'));
  return lines;
}

