// pembayaran/components/RiwayatDialog0483.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0483(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.notice'));
  lines.push(t('pembayaran.summary.action'));
  lines.push(t('pembayaran.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.note'));
  lines.push(t("pembayaran.list.action"));
  lines.push("pakai t('pembayaran.empty.label') untuk teks");
  return lines;
}

