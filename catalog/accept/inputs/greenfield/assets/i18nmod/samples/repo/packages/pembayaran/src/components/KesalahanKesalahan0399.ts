// pembayaran/components/KesalahanKesalahan0399.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKesalahan0399(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.header.label') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.dialog.title"));
  // TODO: t('pembayaran.list.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

