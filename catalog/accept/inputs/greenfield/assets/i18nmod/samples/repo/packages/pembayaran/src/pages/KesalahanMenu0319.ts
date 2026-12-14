// pembayaran/pages/KesalahanMenu0319.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanMenu0319(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.list.cta'));
  lines.push(t('pembayaran.error.note'));
  lines.push(t('pembayaran.footer.action'));
  lines.push(t("pembayaran.footer.subtitle"));
  return lines;
}

