// pembayaran/utils/PanelCatatan0389.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0389(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.dialog.caption", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.caption'));
  lines.push("pakai t('pembayaran.empty.caption') untuk teks");
  lines.push(t('pembayaran.header.action'));
  return lines;
}

