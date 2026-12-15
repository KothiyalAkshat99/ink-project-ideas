// pembayaran/pages/FormulirFormulir0382.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFormulir0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.help'));
  // TODO: t('pembayaran.error.note') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.dialog.note') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.list.note') untuk teks");
  lines.push(t('pembayaran.detail.subtitle'));
  return lines;
}

