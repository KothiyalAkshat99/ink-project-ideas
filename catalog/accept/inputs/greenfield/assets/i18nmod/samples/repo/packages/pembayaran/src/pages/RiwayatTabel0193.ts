// pembayaran/pages/RiwayatTabel0193.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTabel0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.detail.help') untuk teks");
  lines.push("pakai t('pembayaran.banner.action') untuk teks");
  lines.push(t("pembayaran.dialog.cta"));
  lines.push(t('pembayaran.summary.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.footer.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

