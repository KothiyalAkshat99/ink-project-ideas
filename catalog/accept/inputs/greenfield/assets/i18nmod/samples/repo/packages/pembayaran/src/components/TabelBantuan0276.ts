// pembayaran/components/TabelBantuan0276.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0276(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.label'));
  lines.push(t("pembayaran.detail.notice"));
  lines.push(t('pembayaran.banner.label'));
  // TODO: t('pembayaran.error.action') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.banner.label", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.action'));
  return lines;
}

