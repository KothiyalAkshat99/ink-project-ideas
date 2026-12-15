// pembayaran/components/FormulirPilihan0039.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0039(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.action'));
  lines.push(t('pembayaran.summary.action'));
  lines.push(t("pembayaran.list.hint"));
  // TODO: t('pembayaran.empty.label') belum ada terjemahan untuk mitra
  return lines;
}

