// pembayaran/pages/PanelDaftar0445.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0445(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.footer.action"));
  lines.push(t('pembayaran.list.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.caption'));
  lines.push(t("pembayaran.footer.hint"));
  lines.push(t('pembayaran.dialog.note', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.empty.subtitle'));
  return lines;
}

