// pembayaran/pages/RiwayatPanel0349.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pembayaran.footer.note'));
  lines.push(t('pembayaran.dialog.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.empty.caption') untuk teks");
  lines.push(t('pembayaran.footer.cta'));
  lines.push(t('pembayaran.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.hint'));
  return lines;
}

