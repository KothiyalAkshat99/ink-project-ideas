// pembayaran/utils/RingkasanCatatan0344.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0344(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.help', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.notice') untuk teks");
  lines.push(t("pembayaran.footer.notice"));
  lines.push(t('pembayaran.banner.notice'));
  lines.push(t('pembayaran.detail.action'));
  lines.push(tracker.t('klik'));
  return lines;
}

